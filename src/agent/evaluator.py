import json
import shutil
from pathlib import Path

from ..integrations.claude_client import ClaudeVisionClient
from ..prompts.image_evaluator import IMAGE_EVAL_PROMPT, compute_weighted_score


class ImageEvaluator:
    def __init__(self, claude: ClaudeVisionClient, score_threshold: float = 7.0):
        self.claude = claude
        self.score_threshold = score_threshold

    def evaluate_batch(
        self,
        image_paths: list[str],
        brand_brief: dict,
        selected_dir: Path,
    ) -> list[dict]:
        results = []
        for path in image_paths:
            result = self._evaluate_single(path, brand_brief)
            results.append(result)
            if result["recommendation"] == "SELECT":
                shutil.copy(path, selected_dir / Path(path).name)
        return results

    def _evaluate_single(self, image_path: str, brand_brief: dict) -> dict:
        prompt = IMAGE_EVAL_PROMPT.format(
            brand_name=brand_brief.get("brand_name", "Unknown"),
            style_category=brand_brief.get("style_category", "editorial"),
            mood=", ".join(brand_brief.get("mood", ["stylish"])),
            image_path=image_path,
            threshold=self.score_threshold,
        )
        try:
            result = self.claude.analyze_image_as_json(image_path, prompt)
            result["weighted_total"] = compute_weighted_score(result["scores"])
            result["recommendation"] = (
                "SELECT" if result["weighted_total"] >= self.score_threshold else "SKIP"
            )
        except Exception as exc:
            result = {
                "image_path": image_path,
                "scores": {},
                "weighted_total": 6.0,
                "recommendation": "SKIP",
                "notes": f"Evaluation error: {exc}",
            }
        return result

    def lower_threshold_and_reselect(
        self, results: list[dict], selected_dir: Path, fallback_threshold: float = 6.5
    ) -> list[dict]:
        reselected = []
        for r in results:
            if r["weighted_total"] >= fallback_threshold and r["recommendation"] == "SKIP":
                r["recommendation"] = "SELECT (fallback)"
                r["notes"] += " | Selected via fallback threshold"
                shutil.copy(r["image_path"], selected_dir / Path(r["image_path"]).name)
                reselected.append(r)
        return reselected
