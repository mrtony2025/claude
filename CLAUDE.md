# AI Fashion Marketing Agent

Automated end-to-end fashion content campaign generator using Claude + Higgsfield + Kling 3.0.

## Quick start

```bash
cp .env.example .env   # fill in your API keys
pip install -r requirements.txt
python main.py product.jpg --brand "Right Hip Fashion"
```

## Project layout

```
├── main.py                          # CLI entry point
├── sop/
│   └── ai-marketing-agent-sop.md   # Full SOP documentation
├── skills/
│   └── fashion-marketing-agent.md  # Claude Code skill definition
├── src/
│   ├── agent/
│   │   ├── marketing_agent.py      # Main orchestrator (FashionMarketingAgent)
│   │   └── evaluator.py            # Image scoring + selection (ImageEvaluator)
│   ├── integrations/
│   │   ├── higgsfield.py           # Higgsfield image generation API client
│   │   ├── kling.py                # Kling 3.0 video generation API client
│   │   └── claude_client.py        # Claude vision + text wrapper
│   └── prompts/
│       ├── brand_research.py       # Brand analysis prompt
│       ├── image_prompt_generator.py # Style-aware prompt builder
│       └── image_evaluator.py      # Vision scoring prompt + weight formula
└── config/
    └── settings.py                 # Environment-based configuration
```

## Environment variables

| Variable              | Required | Default    | Description                      |
|-----------------------|----------|------------|----------------------------------|
| ANTHROPIC_API_KEY     | Yes      | —          | Claude API key                   |
| HIGGSFIELD_API_KEY    | Yes      | —          | Higgsfield image generation key  |
| KLING_API_KEY         | Yes      | —          | Kling 3.0 video generation key   |
| OUTPUT_DIR            | No       | ./output   | Where to save generated assets   |
| SCORE_THRESHOLD       | No       | 7.0        | Min image score to SELECT (1-10) |
| MAX_IMAGES_PER_STYLE  | No       | 4          | Images generated per visual style|

## CLI usage

```bash
# Single product image, auto-detect brand
python main.py jacket.jpg

# Multiple images, named brand, custom output
python main.py img1.jpg img2.jpg --brand "Right Hip" --output ./campaigns/rh

# Lower threshold for more images selected
python main.py product.jpg --threshold 6.5 --images-per-style 6
```

## Agent workflow (6 steps)

1. **Brand research** — Claude Vision analyzes product image → `brand_brief.json`
2. **Prompt generation** — 5 style prompts built from brand brief → `prompts.json`
3. **Image generation** — Higgsfield generates 4 images × 5 styles = 20 images
4. **Evaluation & selection** — Claude Vision scores each image; top images copied to `selected/`
5. **Video generation** — Kling 3.0 animates each selected image → MP4
6. **Packaging** — `campaign_report.md` + ZIP archive delivered

## Extending

- Add new visual styles: edit `STYLE_ENVIRONMENTS` in `src/prompts/image_prompt_generator.py`
- Add new motion presets: edit `MOTION_PRESETS` in `src/integrations/kling.py`
- Adjust scoring weights: edit `compute_weighted_score` in `src/prompts/image_evaluator.py`
- See full SOP: `sop/ai-marketing-agent-sop.md`
- See Claude Code skill: `skills/fashion-marketing-agent.md`
