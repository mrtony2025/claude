"""
FashionMarketingAgent v2 — Computer Use architecture.

Instead of calling Higgsfield/Kling REST APIs, this agent uses Claude Computer Use
to operate the actual browser UI — exactly as demonstrated by @taion_aiwork.
"""
import json
import time
from pathlib import Path

from ..computer_use.agent import ComputerUseAgent
from ..integrations.claude_client import ClaudeVisionClient
from ..prompts.brand_research import BRAND_RESEARCH_PROMPT
from ..prompts.system_prompt import MARKETING_AGENT_SYSTEM_PROMPT, BRAND_ANALYSIS_SYSTEM
from ..prompts.image_prompt_generator import STYLE_ENVIRONMENTS


class FashionMarketingAgent:
    """
    Orchestrates the end-to-end fashion marketing campaign.

    Flow:
      1. Analyze product images (Claude Vision — no browser)
      2. Generate style prompts (Claude text — no browser)
      3. Open Higgsfield → generate images → evaluate → download  (Computer Use)
      4. Open Kling → generate videos → download                   (Computer Use)
      5. Print summary
    """

    def __init__(
        self,
        output_dir: Path,
        character_name: str = "TaiOn",
        num_styles: int = 3,
        generations_per_style: int = 24,
        score_threshold: float = 7.0,
        verbose: bool = True,
    ):
        self.output_dir = output_dir
        self.character_name = character_name
        self.num_styles = num_styles
        self.generations_per_style = generations_per_style
        self.score_threshold = score_threshold
        self.verbose = verbose

        self._vision = ClaudeVisionClient()
        self._cu_agent = ComputerUseAgent(verbose=verbose)
        output_dir.mkdir(parents=True, exist_ok=True)

    def run(self, product_images: list[str], brand_name: str | None = None) -> None:
        start = time.time()
        self._print_header()

        # ── Step 1: Brand analysis (no browser) ─────────────────────────────
        self._log(1, "Analyzing brand & visual identity...")
        brand_brief = self._analyze_brand(product_images[0], brand_name)
        self._save_json(brand_brief, "brand_brief.json")
        self._log(1, f"Brand: {brand_brief['collection_name']} | Style: {brand_brief['style_category']}")

        # ── Step 2: Build prompts (no browser) ──────────────────────────────
        self._log(2, "Building style prompts...")
        prompts = self._build_prompts(brand_brief)
        self._save_json({"prompts": prompts}, "prompts.json")
        self._log(2, f"{len(prompts)} prompts ready")

        # ── Step 3: Higgsfield — image generation (Computer Use) ─────────────
        self._log(3, "Starting Higgsfield image generation (Computer Use)...")
        higgsfield_instruction = self._build_higgsfield_instruction(brand_brief, prompts)
        self._cu_agent.run(
            instruction=higgsfield_instruction,
            system_prompt=MARKETING_AGENT_SYSTEM_PROMPT,
            context_images=product_images,
        )
        self._log(3, "Higgsfield generation + selection complete")

        # ── Step 4: Kling — video generation (Computer Use) ──────────────────
        downloaded_images = list((self.output_dir).glob("*.jpg")) + list((self.output_dir).glob("*.png"))
        if downloaded_images:
            self._log(4, f"Generating videos for {len(downloaded_images)} selected images (Computer Use)...")
            kling_instruction = self._build_kling_instruction(downloaded_images, brand_brief)
            self._cu_agent.run(
                instruction=kling_instruction,
                system_prompt=MARKETING_AGENT_SYSTEM_PROMPT,
            )
            self._log(4, "Kling video generation complete")
        else:
            self._log(4, "No downloaded images found — skipping video generation")

        # ── Summary ─────────────────────────────────────────────────────────
        elapsed = time.time() - start
        images = list(self.output_dir.glob("*.jpg")) + list(self.output_dir.glob("*.png"))
        videos = list(self.output_dir.glob("*.mp4"))
        self._print_summary(len(images), len(videos), elapsed)

    # ── Private helpers ──────────────────────────────────────────────────────

    def _analyze_brand(self, image_path: str, brand_name: str | None) -> dict:
        brief = self._vision.analyze_image_as_json(
            image_path,
            BRAND_RESEARCH_PROMPT,
        )
        if brand_name:
            brief["collection_name"] = brand_name
        brief.setdefault("preferred_character", self.character_name)
        return brief

    def _build_prompts(self, brief: dict) -> list[dict]:
        style_keys = list(STYLE_ENVIRONMENTS.keys())[: self.num_styles]
        key_pieces_str = ", ".join(brief.get("key_pieces", ["fashion outfit"]))
        mood_str = ", ".join(brief.get("mood", ["stylish"]))

        prompts = []
        for style_key in style_keys:
            env = STYLE_ENVIRONMENTS[style_key]
            prompt_text = (
                f"{brief['preferred_character']}, full body shot, "
                f"wearing {key_pieces_str}, "
                f"{env['environment']}, {env['lighting']}, "
                f"shot on {env['camera']}, {env['visual_style']}, "
                f"{mood_str} mood, ultra-realistic, 8K resolution, "
                f"fashion editorial quality, sharp fabric texture details, "
                f"no watermark, no text overlay"
            )
            prompts.append({
                "style_key": style_key,
                "display_name": style_key.replace("_", " ").title(),
                "prompt": prompt_text,
                "negative_prompt": (
                    "blurry, low quality, distorted limbs, wrong anatomy, extra fingers, "
                    "watermark, overexposed, underexposed, generic stock photo feel"
                ),
            })
        return prompts

    def _build_higgsfield_instruction(self, brief: dict, prompts: list[dict]) -> str:
        prompts_block = "\n\n".join(
            f"Style {i+1}: {p['display_name']}\nPrompt: {p['prompt']}\nNegative: {p['negative_prompt']}"
            for i, p in enumerate(prompts)
        )
        download_dir = str(self.output_dir.resolve())
        return f"""You are running the Higgsfield image generation phase of a fashion campaign.

Collection: {brief.get('collection_name', 'Fashion Collection')}
Character to use: {brief.get('preferred_character', self.character_name)}
Save all downloads to: {download_dir}
Generations per style: {self.generations_per_style}
Image selection threshold: {self.score_threshold}/10

Here are the {len(prompts)} prompts to run (one per style):
{prompts_block}

For each style:
1. Navigate to https://higgsfield.ai (or switch to its tab if already open)
2. Select character "{brief.get('preferred_character', self.character_name)}" from the character dropdown
3. Triple-click the prompt field, then type the style prompt exactly
4. Triple-click the negative prompt field, then type the negative prompt
5. Enable Boost Speed
6. Set generations to {self.generations_per_style}
7. Click Generate and wait for the full grid to appear
8. Take a screenshot of the results
9. Evaluate each image — select those scoring ≥ {self.score_threshold}/10
10. Right-click each selected image → Save to {download_dir}
    Name format: style_{{style_number}}_{{image_number:02d}}.jpg
11. Proceed to the next style

After all styles are done, report: how many images were generated, how many selected, and list their filenames."""

    def _build_kling_instruction(self, image_paths: list[Path], brief: dict) -> str:
        files_list = "\n".join(f"- {p.name}" for p in image_paths[:5])
        download_dir = str(self.output_dir.resolve())
        return f"""You are running the Kling video generation phase of a fashion campaign.

Downloaded images to process (use up to 5):
{files_list}

All files are in: {download_dir}
Save all videos to the same directory: {download_dir}

For each image:
1. Navigate to https://kling.ai (or Cinema Studio 3.0)
2. Click "Image to Video"
3. Upload the image file from {download_dir}
4. Choose a motion type based on the filename:
   - studio  → "Subtle zoom"
   - outdoor → "Parallax"
   - urban   → "Handheld"
   - editorial → "Slow dolly"
   - golden  → "Slow zoom in"
   - (default) → "Slow zoom in"
5. Set duration to 5 seconds
6. Click Generate and wait (take a screenshot every 20s to check progress)
7. Click Download when done
8. Name the video: same stem as the image + .mp4

After all videos are done, report the filenames of all videos created."""

    def _save_json(self, data: dict, filename: str):
        (self.output_dir / filename).write_text(json.dumps(data, indent=2, ensure_ascii=False))

    def _log(self, step: int, msg: str):
        if self.verbose:
            print(f"[{step}/4] {msg}")

    def _print_header(self):
        print(f"\n{'='*60}")
        print("  AI FASHION MARKETING AGENT  (Computer Use v2)")
        print(f"{'='*60}\n")

    def _print_summary(self, n_images: int, n_videos: int, elapsed: float):
        print(f"\n{'='*60}")
        print("  CAMPAIGN COMPLETE")
        print(f"  Images downloaded : {n_images}")
        print(f"  Videos created    : {n_videos}")
        print(f"  Total runtime     : {elapsed/60:.1f} minutes")
        print(f"  Output directory  : {self.output_dir}")
        print(f"\n  Next steps:")
        print("  • TikTok / Reels  → use videos (already 9:16)")
        print("  • Instagram Feed  → use editorial + studio images")
        print("  • A/B test        → pair 2 images same outfit, different style")
        print(f"{'='*60}\n")
