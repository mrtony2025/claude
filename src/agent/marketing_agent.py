import json
import time
import zipfile
from datetime import datetime
from pathlib import Path

from ..integrations.claude_client import ClaudeVisionClient
from ..integrations.higgsfield import HiggsfieldClient
from ..integrations.kling import KlingClient
from ..prompts.brand_research import BRAND_RESEARCH_PROMPT
from ..prompts.image_prompt_generator import build_image_prompt
from .evaluator import ImageEvaluator


class FashionMarketingAgent:
    def __init__(
        self,
        output_dir: Path,
        score_threshold: float = 7.0,
        images_per_style: int = 4,
    ):
        self.output_dir = output_dir
        self.score_threshold = score_threshold
        self.images_per_style = images_per_style

        self.claude = ClaudeVisionClient()
        self.higgsfield = HiggsfieldClient()
        self.kling = KlingClient()
        self.evaluator = ImageEvaluator(self.claude, score_threshold)

        self._setup_dirs()

    def _setup_dirs(self):
        for subdir in ["images/raw", "images/selected", "videos"]:
            (self.output_dir / subdir).mkdir(parents=True, exist_ok=True)

    def run(self, product_images: list[str], brand_name: str | None = None) -> Path:
        start = time.time()
        print(f"\n{'='*60}")
        print("  AI FASHION MARKETING AGENT")
        print(f"{'='*60}\n")

        # Step 1: Brand research
        print("[1/6] Analyzing brand & visual identity...")
        brand_brief = self._research_brand(product_images[0], brand_name)
        self._save_json(brand_brief, "brand_brief.json")
        print(f"      Brand: {brand_brief['brand_name']} | Style: {brand_brief['style_category']}\n")

        # Step 2: Prompt generation
        print("[2/6] Generating style prompts...")
        prompts = self._build_prompts(brand_brief)
        self._save_json({"styles": prompts}, "prompts.json")
        print(f"      {len(prompts)} style prompts created\n")

        # Step 3: Image generation
        print("[3/6] Generating images with Higgsfield...")
        all_image_paths = self._generate_images(prompts)
        total_generated = sum(len(p) for p in all_image_paths.values())
        print(f"      {total_generated} images generated\n")

        # Step 4: Evaluation & selection
        print("[4/6] Evaluating images with Claude Vision...")
        selected_dir = self.output_dir / "images/selected"
        eval_results, selected_paths = self._evaluate_and_select(all_image_paths, brand_brief, selected_dir)
        self._save_json(eval_results, "evaluation_report.json")
        print(f"      {len(selected_paths)} / {total_generated} images selected (threshold: {self.score_threshold})\n")

        # Step 5: Video generation
        print("[5/6] Generating videos with Kling 3.0...")
        video_results = self._generate_videos(selected_paths)
        successful_videos = [v for v in video_results if v.success]
        print(f"      {len(successful_videos)} videos created\n")

        # Step 6: Package
        print("[6/6] Packaging campaign...")
        report_path = self._write_campaign_report(brand_brief, eval_results, video_results)
        zip_path = self._zip_output(brand_brief["brand_name"])

        elapsed = time.time() - start
        print(f"\n{'='*60}")
        print("  CAMPAIGN COMPLETE")
        print(f"  Images selected : {len(selected_paths)} / {total_generated}")
        print(f"  Videos created  : {len(successful_videos)}")
        print(f"  Total runtime   : {elapsed/60:.1f}m")
        print(f"  Output          : {zip_path.name}")
        print(f"{'='*60}\n")

        return zip_path

    def _research_brand(self, image_path: str, brand_name: str | None) -> dict:
        brief = self.claude.analyze_image_as_json(image_path, BRAND_RESEARCH_PROMPT)
        if brand_name:
            brief["brand_name"] = brand_name
        return brief

    def _build_prompts(self, brand_brief: dict) -> list[dict]:
        product_desc = (
            f"{brand_brief['style_category']} fashion item in {', '.join(brand_brief['color_palette'][:2])}"
        )
        model_desc = brand_brief["target_audience"]
        mood = ", ".join(brand_brief["mood"])
        prompts = []

        for i, style in enumerate(brand_brief["recommended_styles"], 1):
            style_slug = style["name"]
            prompt_text, neg_prompt = build_image_prompt(product_desc, model_desc, mood, style_slug)
            prompts.append({
                "style_id": f"s{i:03d}",
                "style_name": style_slug,
                "display_name": style.get("display_name", style_slug),
                "prompt": prompt_text,
                "negative_prompt": neg_prompt,
                "higgsfield_params": {
                    "width": 1080,
                    "height": 1350,
                    "steps": 30,
                    "cfg_scale": 7.5,
                    "num_images": self.images_per_style,
                },
            })
        return prompts

    def _generate_images(self, prompts: list[dict]) -> dict[str, list[str]]:
        all_paths: dict[str, list[str]] = {}
        for i, style in enumerate(prompts, 1):
            raw_dir = self.output_dir / "images/raw" / style["style_id"]
            result = self.higgsfield.generate(
                prompt=style["prompt"],
                negative_prompt=style["negative_prompt"],
                style_id=style["style_id"],
                output_dir=raw_dir,
                **style["higgsfield_params"],
            )
            status = "✓" if result.success else f"✗ ({result.error})"
            n = len(result.image_paths)
            print(f"      [{i}/{len(prompts)}] {style['display_name']}: {n} images {status}")
            all_paths[style["style_id"]] = result.image_paths
        return all_paths

    def _evaluate_and_select(
        self,
        all_image_paths: dict[str, list[str]],
        brand_brief: dict,
        selected_dir: Path,
    ) -> tuple[list[dict], list[str]]:
        all_results = []
        for style_id, paths in all_image_paths.items():
            results = self.evaluator.evaluate_batch(paths, brand_brief, selected_dir)
            all_results.extend(results)

        selected = [r["image_path"] for r in all_results if "SELECT" in r["recommendation"]]

        if len(selected) < 3:
            print("      < 3 images passed threshold — applying fallback (6.5)...")
            extras = self.evaluator.lower_threshold_and_reselect(all_results, selected_dir)
            selected += [r["image_path"] for r in extras]

        return all_results, selected

    def _generate_videos(self, selected_paths: list[str]) -> list:
        video_dir = self.output_dir / "videos"
        results = []
        for i, image_path in enumerate(selected_paths, 1):
            style_name = Path(image_path).parent.parent.name
            result = self.kling.generate_video(image_path, style_name, video_dir)
            status = "✓" if result.success else f"✗ ({result.error})"
            print(f"      [{i}/{len(selected_paths)}] {Path(image_path).name} → video {status}")
            results.append(result)
        return results

    def _write_campaign_report(
        self, brand_brief: dict, eval_results: list[dict], video_results: list
    ) -> Path:
        date_str = datetime.now().strftime("%Y-%m-%d")
        lines = [
            f"# Campaign Report — {brand_brief['brand_name']} — {date_str}\n",
            "## Brand Brief\n",
            f"- **Style:** {brand_brief['style_category']}",
            f"- **Audience:** {brand_brief['target_audience']}",
            f"- **Mood:** {', '.join(brand_brief['mood'])}\n",
            "## Selected Images\n",
            "| # | File | Score | Notes |",
            "|---|------|-------|-------|",
        ]
        selected = [r for r in eval_results if "SELECT" in r["recommendation"]]
        for i, r in enumerate(selected, 1):
            fname = Path(r["image_path"]).name
            score = f"{r['weighted_total']:.1f}"
            lines.append(f"| {i} | {fname} | {score} | {r.get('notes', '')} |")

        lines += [
            "\n## Video Assets\n",
            "| # | Video | Source Image |",
            "|---|-------|--------------|",
        ]
        for i, v in enumerate(video_results, 1):
            if v.success:
                lines.append(f"| {i} | {Path(v.video_path).name} | {Path(v.image_path).name} |")

        lines += [
            "\n## Platform Recommendations\n",
            "- **TikTok:** Use videos with dynamic motion (handheld / parallax styles)",
            "- **Instagram Feed:** Use best composition images (score ≥ 8.0)",
            "- **Instagram Story:** Crop selected images to 9:16 ratio",
            "- **Facebook Ads:** Pair editorial images with clean studio shots for A/B\n",
            "## Suggested Captions\n",
            f"**{brand_brief['style_category'].title()} Style:**",
            f'> "{brand_brief["mood"][0].title()}. Bold. {brand_brief["brand_name"]}." #OOTD #FashionCampaign',
        ]

        report_path = self.output_dir / "campaign_report.md"
        report_path.write_text("\n".join(lines))
        return report_path

    def _zip_output(self, brand_name: str) -> Path:
        date_str = datetime.now().strftime("%Y%m%d")
        safe_name = brand_name.replace(" ", "_")
        zip_path = self.output_dir.parent / f"campaign_{safe_name}_{date_str}.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for file in self.output_dir.rglob("*"):
                if file.is_file():
                    zf.write(file, file.relative_to(self.output_dir.parent))
        return zip_path

    def _save_json(self, data: dict | list, filename: str):
        path = self.output_dir / filename
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False))

    def close(self):
        self.higgsfield.close()
        self.kling.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
