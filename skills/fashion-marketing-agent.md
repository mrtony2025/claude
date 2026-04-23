# Skill: AI Fashion Marketing Agent (Computer Use)
**Version:** 2.0 — Architecture: Claude Computer Use + Higgsfield UI + Kling UI
**Trigger:** User provides product image(s) and asks for a marketing campaign.

---

## When to invoke this skill

Invoke when user says:
- "Tạo campaign cho sản phẩm này"
- "Chạy AI marketing agent"
- "Tạo ảnh + video quảng cáo tự động"
- `/fashion-campaign` or `/marketing-agent`

---

## Architecture overview

This skill uses **Claude Computer Use** (not direct API calls to Higgsfield/Kling).
Claude controls an actual browser window — exactly as shown in the @taion_aiwork demo.

```
User instruction
      ↓
Claude (Opus 4.7 + computer_20250124 tool)
      ↓ screenshot → decide → act → screenshot → repeat
   Browser
   ├── higgsfield.ai  →  generate 24 images
   └── kling.ai       →  generate 5 videos
```

**Key Computer Use log patterns (as seen in demo):**
- `Triple-clicked at (x, y)` → select all text in prompt field before typing
- `Typed 'TaiOn, full body shot…'` → Claude types the full prompt itself
- `Successfully captured screenshot of region…` → Claude reads its own output visually

---

## Pre-flight checklist (verify before starting)

```python
# Confirm all of these are true before running:
assert browser_logged_in("higgsfield.ai")   # session active
assert browser_logged_in("kling.ai")        # session active
assert character_exists("TaiOn")            # or user's custom character
assert plan_supports_24_parallel()          # Nano Banana Pro or equivalent
assert env_var_set("ANTHROPIC_API_KEY")
```

If any fails → print actionable fix and halt.

---

## Execution steps

### STEP 1 — Analyze product image (Claude Vision, no browser)

Analyze the uploaded image **before** opening any browser:

```
Prompt to Claude:
"Analyze this fashion product image. Return JSON:
{
  'collection_name': '<name or inferred>',
  'key_pieces': ['<item1>', '<item2>', ...],
  'style_category': '<streetwear|luxury|casual|editorial|athletic>',
  'color_palette': ['<color1>', '<color2>', '<color3>'],
  'mood': ['<adj1>', '<adj2>', '<adj3>'],
  'preferred_character': 'TaiOn',
  'num_styles': 3
}"
```

Save as `brand_brief` in agent memory.

---

### STEP 2 — Generate prompts (Claude text, no browser)

For each style (e.g. studio_clean, urban_street, editorial), generate:

**Prompt template:**
```
{character_name}, full body shot, wearing {outfit_description},
{environment}, {lighting},
shot on {camera}, {visual_style},
{mood} mood, ultra-realistic, 8K, fashion editorial quality,
sharp fabric texture details, no watermark
```

**Negative prompt (fixed):**
```
blurry, low quality, distorted limbs, wrong anatomy, extra fingers,
watermark, overexposed, underexposed, generic stock photo
```

Store 3–5 prompts in `prompts_list[]`.

---

### STEP 3 — Open Higgsfield and generate images (Computer Use)

Execute this **exact Computer Use sequence** for each prompt:

```
screenshot()
→ navigate to https://higgsfield.ai (if not already open)
→ screenshot() [confirm loaded]
→ click character selector dropdown
→ click "{character_name}" from list
→ screenshot() [confirm character selected]
→ triple_click(prompt_input_field)        ← IMPORTANT: select-all first
→ type(prompt_text)
→ click(negative_prompt_field)
→ triple_click(negative_prompt_field)
→ type(negative_prompt_text)
→ click(boost_speed_toggle) if not active
→ set generations count to 24
→ click(generate_button)
→ poll every 30s: screenshot() until grid appears
→ final screenshot() of complete results grid
```

After each screenshot of results: **evaluate immediately** (Step 4) before moving to next style.

---

### STEP 4 — Evaluate and download (Computer Use + Vision)

Pass the results-grid screenshot to Claude Vision:

```
"This is a Higgsfield output grid. Number each image left-to-right, top-to-bottom.
Score each 1–10 (brand fit 30%, composition 30%, product visibility 25%, scroll-stop 15%).
Return JSON:
{
  'selected': [{'index': N, 'score': X.X, 'row': R, 'col': C}],
  'skip': [N, ...]
}"
```

Then for each selected image:
```
→ right_click(image at estimated coordinates)
→ click("Save image as...")
→ type("{style}_{index:02d}.jpg")
→ key("Enter")
→ screenshot() to confirm save dialog closed
```

**Fallback if < 3 images selected:** Lower threshold to 6.5, re-select.

---

### STEP 5 — Generate videos (Computer Use)

For each downloaded image (up to 5):

```
→ navigate to https://kling.ai (or Cinema Studio 3.0)
→ click("Image to Video")
→ click("Upload") → select downloaded image file
→ screenshot() [confirm upload success]
→ select motion type based on style:
    studio_clean  → "Subtle zoom"
    urban_street  → "Handheld"
    editorial     → "Slow dolly"
    outdoor       → "Parallax"
    golden_hour   → "Slow zoom in"
→ set duration = 5s
→ click("Generate")
→ poll every 15s via screenshot until done
→ click("Download")
→ screenshot() [confirm download]
```

---

### STEP 6 — Report completion

After all downloads:

```
Print summary:
  ✅ Campaign complete!
  📸 Images selected : {n_selected} / 24
  🎬 Videos created  : {n_videos}
  ⏱  Total time      : {elapsed:.0f} minutes
  📁 Files saved to  : {download_dir}

Next steps:
  • TikTok/Reels: use the videos (vertical format already)
  • Instagram Feed: use editorial + studio images
  • A/B test: pair 2 images from different styles same outfit
```

---

## Error recovery

| Error | Recovery |
|-------|----------|
| Browser not logged in | Pause, notify user to login, then resume |
| Higgsfield generate fails | Screenshot error, re-click generate once |
| All images score < 6.5 | Re-run with modified prompt (less restrictive) |
| Kling upload fails | Retry upload, check file format (jpg/png only) |
| Screenshot unreadable | Take fresh screenshot, re-analyze |
| Computer Use action misses click target | Take screenshot to re-calibrate coordinates |

---

## Computer Use action reference

```python
# All supported actions (computer_20250124 tool)
{"action": "screenshot"}
{"action": "left_click",       "coordinate": [x, y]}
{"action": "right_click",      "coordinate": [x, y]}
{"action": "double_click",     "coordinate": [x, y]}
{"action": "triple_click",     "coordinate": [x, y]}   # select all text
{"action": "type",             "text": "..."}
{"action": "key",              "text": "Return"}        # or "ctrl+a", "Escape"
{"action": "scroll",           "coordinate": [x, y], "direction": "down", "amount": 3}
{"action": "left_click_drag",  "start_coordinate": [x1,y1], "coordinate": [x2,y2]}
```

---

## Required environment

```bash
ANTHROPIC_API_KEY=sk-ant-...    # must have Computer Use enabled (Opus 4.7)

# Browser setup (do once manually):
# 1. Open Chrome
# 2. Log in to higgsfield.ai
# 3. Log in to kling.ai
# 4. Set up "TaiOn" character on Higgsfield (or your brand character)
# 5. Run: python main.py product.jpg
```

---

## Key differences from v1 (API-based)

| | v1 | v2 (this skill) |
|--|--|--|
| Higgsfield access | REST API + key | Browser UI via Computer Use |
| Kling access | REST API + key | Browser UI via Computer Use |
| Setup complexity | High (API keys, SDKs) | Low (just login to sites) |
| Customization | Limited to API params | Full UI access (any setting) |
| Cost model | Per-image API fee | Monthly plan (Higgsfield) |
| Debug method | Logs | Screenshots (visual) |
