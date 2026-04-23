# Skill: AI Fashion Marketing Agent
**Trigger:** User uploads product image(s) and asks for a marketing campaign, content generation, or photo/video shoot simulation.

---

## When to invoke this skill

Invoke when the user says any of:
- "Tạo campaign cho sản phẩm này"
- "Generate marketing content / photo shoot"
- "Chạy AI marketing agent"
- "Tạo ảnh + video quảng cáo"
- `/fashion-campaign` or `/marketing-agent`

---

## Skill execution steps

Follow these steps **in order**. Do NOT skip steps. Mark progress after each step.

### STEP 1 — Receive & validate inputs

```python
# Required
product_images: list[str]  # paths or URLs to product images (1–5)

# Optional (ask user if missing, use defaults if they say "auto")
brand_name: str            # default: inferred from image
style_brief: str           # default: auto-detect from image
target_platform: list[str] # default: ["tiktok", "instagram"]
num_styles: int            # default: 5
```

Validate:
- At least 1 image provided
- Images are readable (not corrupt)
- API keys present in environment (HIGGSFIELD_API_KEY, KLING_API_KEY, ANTHROPIC_API_KEY)

If any key missing → print actionable error and halt.

---

### STEP 2 — Brand research & brief generation

Use Claude vision to analyze each product image:

```
Analyze this fashion product image and return a JSON with:
{
  "brand_name": "<inferred or provided>",
  "style_category": "<luxury|streetwear|casual|athletic|minimalist|bohemian>",
  "color_palette": ["<hex1>", "<hex2>", "<hex3>"],
  "target_audience": "<description>",
  "mood": ["<adj1>", "<adj2>", "<adj3>"],
  "visual_references": ["<brand/campaign reference>"],
  "avoid": ["<what NOT to include in visuals>"],
  "recommended_styles": [
    {"name": "<style name>", "description": "<1-line description>"}
  ]
}
Return ONLY valid JSON.
```

Save output to `output/brand_brief.json`.

---

### STEP 3 — Prompt generation

For each recommended style, generate a Higgsfield-optimized prompt using this template:

```
[PRODUCT DESCRIPTION]: {detailed description of the product from vision analysis},
worn by {model_description based on target_audience},
[ENVIRONMENT]: {environment matching style},
[LIGHTING]: {lighting setup},
[CAMERA]: {camera angle and lens},
[STYLE]: {visual style descriptor},
[MOOD]: {emotional tone},
ultra-realistic, 8K resolution, fashion editorial quality, sharp fabric details,
no watermark, no text overlay
```

Generate **negative prompt** for all:
```
blurry, low quality, distorted limbs, wrong anatomy, extra fingers,
watermark, logo overlay, jpeg artifacts, overexposed, underexposed,
wrong product color, missing product, generic stock photo feel
```

Save to `output/prompts.json`:
```json
{
  "styles": [
    {
      "style_id": "s001",
      "style_name": "urban_street",
      "prompt": "...",
      "negative_prompt": "...",
      "higgsfield_params": {
        "width": 1080, "height": 1350,
        "steps": 30, "cfg_scale": 7.5,
        "num_images": 4
      }
    }
  ]
}
```

---

### STEP 4 — Mass image generation (Higgsfield)

```python
for style in styles:
    for attempt in range(3):  # retry up to 3 times
        response = higgsfield_client.generate(
            prompt=style["prompt"],
            negative_prompt=style["negative_prompt"],
            **style["higgsfield_params"]
        )
        if response.success:
            save_images(response.images, f"output/images/raw/{style['style_id']}/")
            log_generation(style, response)
            break
        else:
            wait(backoff=[5, 10, 20][attempt])
```

Print progress: `[HIGGSFIELD] Style 2/5 — Generated 4 images ✓`

---

### STEP 5 — AI image evaluation & selection

For each generated image, call Claude vision with this rubric:

```
Score this fashion product image on a scale of 1-10 for each criterion:
1. Brand alignment (does it match: {mood}, {style_category}?)
2. Composition (rule of thirds, visual hierarchy, framing quality)
3. Product visibility (is the fashion item clearly showcased?)
4. Scroll-stop power (would this stop someone scrolling on Instagram/TikTok?)

Return JSON:
{
  "image_path": "...",
  "scores": {
    "brand_alignment": 8.5,
    "composition": 7.0,
    "product_visibility": 9.0,
    "scroll_stop_power": 8.0
  },
  "weighted_total": 8.2,
  "recommendation": "SELECT|SKIP",
  "notes": "One-line observation"
}
```

Weighted total formula:
```
total = (brand_alignment * 0.30) + (composition * 0.30) +
        (product_visibility * 0.25) + (scroll_stop_power * 0.15)
```

Select images with `weighted_total >= 7.0`. If fewer than 3 pass, lower threshold to 6.5 and flag for review.

Copy selected images to `output/images/selected/`.
Save `output/evaluation_report.json`.

---

### STEP 6 — Video generation (Kling 3.0)

For each selected image, generate a video:

```python
MOTION_PRESETS = {
    "studio_clean":    {"motion_type": "subtle_zoom",     "strength": 0.3},
    "outdoor":         {"motion_type": "parallax",         "strength": 0.5},
    "urban_street":    {"motion_type": "handheld_shake",   "strength": 0.4},
    "editorial":       {"motion_type": "slow_dolly",       "strength": 0.4},
    "golden_hour":     {"motion_type": "slow_zoom_in",     "strength": 0.35},
}

for image in selected_images:
    preset = MOTION_PRESETS.get(image.style_name, MOTION_PRESETS["editorial"])
    kling_client.generate_video(
        image_path=image.path,
        duration=5,
        fps=24,
        resolution="1080x1350",
        **preset
    )
```

Save videos to `output/videos/`.

---

### STEP 7 — Package & report

Generate `output/campaign_report.md` with:
- Summary table of all selected images + scores
- Video asset list
- Platform-specific recommendations
- A/B test pairs (agent auto-pairs images of same style/different composition)
- Suggested captions + hashtag sets per platform

Zip entire output folder: `campaign_{brand_name}_{YYYYMMDD}.zip`

Print final summary:
```
Campaign complete!
  Images selected : 6 / 20 generated
  Videos created  : 5
  Total runtime   : 14m 32s
  Output          : campaign_RightHip_20260423.zip
```

---

## Error recovery playbook

| Error                        | Recovery action                                              |
|------------------------------|--------------------------------------------------------------|
| Higgsfield timeout           | Retry 3x with backoff 5/10/20s, skip style if all fail      |
| All images score < 6.5       | Re-generate that style with cfg_scale bumped to 8.5          |
| Kling API error              | Log & skip video; still deliver images                       |
| Claude vision parse error    | Retry with cleaner prompt; use score=6.0 as default fallback |
| Missing API key              | Halt immediately with instruction to set env var             |

---

## Output directory structure

```
output/
├── brand_brief.json
├── prompts.json
├── evaluation_report.json
├── campaign_report.md
├── images/
│   ├── raw/
│   │   ├── s001_urban_street/
│   │   └── s002_studio_clean/
│   └── selected/
│       ├── img_001.jpg
│       └── ...
└── videos/
    ├── vid_001.mp4
    └── ...
```

---

## Environment variables required

```bash
ANTHROPIC_API_KEY=sk-ant-...
HIGGSFIELD_API_KEY=hf-...
KLING_API_KEY=kling-...
OUTPUT_DIR=./output          # optional, default: ./output
MAX_IMAGES_PER_STYLE=4       # optional, default: 4
SCORE_THRESHOLD=7.0          # optional, default: 7.0
```
