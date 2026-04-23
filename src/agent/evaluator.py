"""
ImageEvaluator — standalone vision-based scorer.
Used when you want to re-evaluate already-downloaded images
without running the full Computer Use loop.
"""
import shutil
from pathlib import Path

from ..integrations.claude_client import ClaudeVisionClient
from ..prompts.image_evaluator import IMAGE_EVAL_PROMPT, compute_weighted_score


class ImageEvaluator:
    def __init__(self, score_threshold: float = 7.0):
        self._vision = ClaudeVisionClient()
        self.score_threshold = score_threshold

    def evaluate_directory(self, images_dir: Path, brand_brief: dict, selected_dir: Path) -> list[dict]:
        """Score all images in a directory and copy selected ones to selected_dir."""
        selected_dir.mkdir(parents=True, exist_ok=True)
        image_files = sorted(
            [p for p in images_dir.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png")]
        )
        results = []
        for img_path in image_files:
            result = self._score(str(img_path), brand_brief)
            results.append(result)
            if "SELECT" in result["recommendation"]:
                shutil.copy(img_path, selected_dir / img_path.name)
        return results

    def _score(self, image_path: str, brand_brief: dict) -> dict:
        prompt = IMAGE_EVAL_PROMPT.format(
            brand_name=brand_brief.get("collection_name", "Unknown"),
            style_category=brand_brief.get("style_category", "editorial"),
            mood=", ".join(brand_brief.get("mood", ["stylish"])),
            image_path=image_path,
            threshold=self.score_threshold,
        )
        try:
            result = self._vision.analyze_image_as_json(image_path, prompt)
            result["weighted_total"] = compute_weighted_score(result["scores"])
            result["recommendation"] = "SELECT" if result["weighted_total"] >= self.score_threshold else "SKIP"
        except Exception as exc:
            result = {
                "image_path": image_path,
                "scores": {},
                "weighted_total": 0.0,
                "recommendation": "SKIP",
                "notes": f"Evaluation error: {exc}",
            }
        return result
