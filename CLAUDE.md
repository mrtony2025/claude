# AI Fashion Marketing Agent (Computer Use v2)

Automated end-to-end fashion content campaign generator.  
Claude Opus 4.7 with Computer Use controls Higgsfield.ai and Kling.ai in a real browser —
no separate API keys for image/video generation needed.

## Quick start

```bash
# 1. Install deps
pip install -r requirements.txt

# 2. Set API key
export ANTHROPIC_API_KEY=sk-ant-...

# 3. Pre-requisites (manual, one-time):
#    - Open Chrome, log in to higgsfield.ai (Nano Banana Pro plan)
#    - Log in to kling.ai
#    - Create your character preset on Higgsfield (e.g. "TaiOn")

# 4. Run
python main.py product.jpg --brand "Outfits 25aw" --character TaiOn
```

## Project layout

```
├── main.py                              ← CLI entry point
├── sop/ai-marketing-agent-sop.md       ← Full SOP v2 (Computer Use architecture)
├── skills/fashion-marketing-agent.md   ← Claude Code skill definition v2
│
├── src/
│   ├── computer_use/
│   │   ├── agent.py                    ← Computer Use loop (Claude Opus 4.7)
│   │   └── executor.py                 ← Maps CU actions → pyautogui calls
│   ├── agent/
│   │   ├── marketing_agent.py          ← Main orchestrator (4-step flow)
│   │   └── evaluator.py                ← Standalone vision-based image scorer
│   ├── integrations/
│   │   └── claude_client.py            ← Claude Vision wrapper
│   └── prompts/
│       ├── system_prompt.py            ← Computer Use agent system prompt
│       ├── brand_research.py           ← Brand analysis prompt
│       ├── image_prompt_generator.py   ← Style-aware prompt builder
│       └── image_evaluator.py          ← Vision scoring rubric
└── config/settings.py                  ← Env-based config
```

## Architecture (v2 vs v1)

**v1 (wrong assumption):** Called Higgsfield + Kling REST APIs directly.  
**v2 (actual demo):** Claude Computer Use controls the browser UI — clicks, types, scrolls, screenshots.

```
Claude Opus 4.7 (Computer Use)
    ↓ screenshot → decide → act → screenshot → loop
  Chrome browser
    ├── higgsfield.ai  →  type prompt → generate 24 images → download best
    └── kling.ai       →  upload image → generate video → download
```

## CLI options

```bash
python main.py product.jpg                          # defaults
python main.py img1.jpg img2.jpg \
    --brand "Right Hip SS26" \
    --character TaiOn \
    --styles 5 \
    --generations 24 \
    --threshold 7.0 \
    --output ./campaigns/ss26
```

## 4-step agent flow

1. **Brand analysis** — Claude Vision reads product image → `brand_brief.json`
2. **Prompt generation** — Claude builds style-specific prompts (no browser)
3. **Higgsfield** — Computer Use opens browser, selects character, types prompt, generates 24 images, evaluates via screenshot, downloads best ones
4. **Kling** — Computer Use opens Kling, uploads each selected image, generates 5s video, downloads

## Environment

```bash
ANTHROPIC_API_KEY=sk-ant-...   # Required (must have Computer Use / Opus 4.7)
OUTPUT_DIR=./output             # Optional
SCORE_THRESHOLD=7.0             # Optional
```

## Computer Use requirements

- macOS or Linux with display (or virtual display via Xvfb on servers)
- Python packages: `pyautogui`, `Pillow` (see requirements.txt)
- Chrome browser open and logged in to Higgsfield + Kling
- Screen resolution set to 1920×1080 for best coordinate accuracy

## Extending

- Add visual styles: edit `STYLE_ENVIRONMENTS` in `src/prompts/image_prompt_generator.py`
- Change motion behavior: edit `_build_kling_instruction()` in `src/agent/marketing_agent.py`
- Adjust scoring: edit `compute_weighted_score()` in `src/prompts/image_evaluator.py`
- Tune system prompt: edit `MARKETING_AGENT_SYSTEM_PROMPT` in `src/prompts/system_prompt.py`
