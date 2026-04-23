import os
import time
import httpx
from pathlib import Path
from dataclasses import dataclass


@dataclass
class GenerationResult:
    success: bool
    image_paths: list[str]
    style_id: str
    error: str | None = None


class HiggsfieldClient:
    BASE_URL = "https://api.higgsfield.ai/v1"
    RETRY_BACKOFF = [5, 10, 20]

    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or os.environ["HIGGSFIELD_API_KEY"]
        self._http = httpx.Client(
            base_url=self.BASE_URL,
            headers={"Authorization": f"Bearer {self.api_key}"},
            timeout=120.0,
        )

    def generate(
        self,
        prompt: str,
        negative_prompt: str,
        style_id: str,
        output_dir: Path,
        width: int = 1080,
        height: int = 1350,
        steps: int = 30,
        cfg_scale: float = 7.5,
        num_images: int = 4,
        seed: int = -1,
    ) -> GenerationResult:
        output_dir.mkdir(parents=True, exist_ok=True)

        for attempt, wait_sec in enumerate([0] + self.RETRY_BACKOFF):
            if wait_sec:
                time.sleep(wait_sec)
            try:
                resp = self._http.post(
                    "/generate",
                    json={
                        "model": "higgsfield-fashion-v2",
                        "prompt": prompt,
                        "negative_prompt": negative_prompt,
                        "width": width,
                        "height": height,
                        "steps": steps,
                        "cfg_scale": cfg_scale,
                        "num_images": num_images,
                        "seed": seed,
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                paths = self._download_images(data["images"], style_id, output_dir)
                return GenerationResult(success=True, image_paths=paths, style_id=style_id)
            except Exception as exc:
                if attempt == len(self.RETRY_BACKOFF):
                    return GenerationResult(
                        success=False, image_paths=[], style_id=style_id, error=str(exc)
                    )

        return GenerationResult(success=False, image_paths=[], style_id=style_id, error="max retries exceeded")

    def _download_images(self, image_urls: list[str], style_id: str, output_dir: Path) -> list[str]:
        saved = []
        for i, url in enumerate(image_urls):
            resp = httpx.get(url, timeout=60.0)
            resp.raise_for_status()
            path = output_dir / f"{style_id}_{i:02d}.jpg"
            path.write_bytes(resp.content)
            saved.append(str(path))
        return saved

    def close(self):
        self._http.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
