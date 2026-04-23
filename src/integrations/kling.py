import os
import time
import httpx
from pathlib import Path
from dataclasses import dataclass


MOTION_PRESETS: dict[str, dict] = {
    "studio_clean":  {"motion_type": "subtle_zoom",   "motion_strength": 0.30},
    "outdoor":       {"motion_type": "parallax",       "motion_strength": 0.50},
    "urban_street":  {"motion_type": "handheld_shake", "motion_strength": 0.40},
    "editorial":     {"motion_type": "slow_dolly",     "motion_strength": 0.40},
    "golden_hour":   {"motion_type": "slow_zoom_in",   "motion_strength": 0.35},
}
DEFAULT_PRESET = MOTION_PRESETS["editorial"]


@dataclass
class VideoResult:
    success: bool
    video_path: str | None
    image_path: str
    error: str | None = None


class KlingClient:
    BASE_URL = "https://api.kling.ai/v1"
    POLL_INTERVAL = 10
    MAX_POLLS = 30

    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or os.environ["KLING_API_KEY"]
        self._http = httpx.Client(
            base_url=self.BASE_URL,
            headers={"Authorization": f"Bearer {self.api_key}"},
            timeout=60.0,
        )

    def generate_video(
        self,
        image_path: str,
        style_name: str,
        output_dir: Path,
        duration: int = 5,
        fps: int = 24,
        resolution: str = "1080x1350",
    ) -> VideoResult:
        output_dir.mkdir(parents=True, exist_ok=True)
        preset = MOTION_PRESETS.get(style_name, DEFAULT_PRESET)

        try:
            with open(image_path, "rb") as f:
                upload_resp = self._http.post("/upload", files={"file": f})
            upload_resp.raise_for_status()
            image_url = upload_resp.json()["url"]

            job_resp = self._http.post(
                "/videos/generate",
                json={
                    "model": "kling-3.0",
                    "image_url": image_url,
                    "duration": duration,
                    "fps": fps,
                    "resolution": resolution,
                    **preset,
                },
            )
            job_resp.raise_for_status()
            job_id = job_resp.json()["job_id"]

            video_url = self._poll_until_ready(job_id)
            video_path = self._download_video(video_url, image_path, output_dir)
            return VideoResult(success=True, video_path=video_path, image_path=image_path)

        except Exception as exc:
            return VideoResult(success=False, video_path=None, image_path=image_path, error=str(exc))

    def _poll_until_ready(self, job_id: str) -> str:
        for _ in range(self.MAX_POLLS):
            time.sleep(self.POLL_INTERVAL)
            resp = self._http.get(f"/videos/{job_id}")
            resp.raise_for_status()
            data = resp.json()
            if data["status"] == "completed":
                return data["video_url"]
            if data["status"] == "failed":
                raise RuntimeError(f"Kling job {job_id} failed: {data.get('error')}")
        raise TimeoutError(f"Kling job {job_id} did not complete within timeout")

    def _download_video(self, url: str, source_image: str, output_dir: Path) -> str:
        stem = Path(source_image).stem
        path = output_dir / f"{stem}.mp4"
        resp = httpx.get(url, timeout=120.0)
        resp.raise_for_status()
        path.write_bytes(resp.content)
        return str(path)

    def close(self):
        self._http.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
