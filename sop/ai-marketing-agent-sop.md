# SOP: AI Marketing Agent – Fashion Content Campaign
**Version:** 1.0 | **Date:** 2026-04-23 | **Owner:** AI Worker Team

---

## 1. Mục tiêu

Tự động hóa toàn bộ quy trình tạo content marketing thời trang (ảnh + video) từ một tấm ảnh sản phẩm, sử dụng Claude Code làm "não" điều phối, Higgsfield để generate ảnh, và Kling 3.0 để render video.

**Thời gian chạy mục tiêu:** 10–20 phút / campaign.  
**Đầu vào:** 1–5 ảnh sản phẩm gốc.  
**Đầu ra:** Bộ ảnh + video sẵn sàng đăng TikTok / Instagram / Facebook.

---

## 2. Vai trò & Công cụ

| Vai trò         | Công cụ                       | Trách nhiệm                                         |
|-----------------|-------------------------------|-----------------------------------------------------|
| Orchestrator    | Claude (Sonnet 4.6 / Opus 4.7)| Phân tích brand, viết prompt, đánh giá, điều phối  |
| Image Generator | Higgsfield API                | Mass generate ảnh fashion từ prompt                 |
| Video Renderer  | Kling 3.0 API                 | Chuyển ảnh đã chọn → video cinematic               |
| Runtime         | Claude Code CLI               | Chạy code, gọi API, lưu file, tự kiểm tra output   |

---

## 3. Quy trình chuẩn (SOP Flow)

```
[INPUT]
  └─ Ảnh sản phẩm + tên brand (+ style brief tùy chọn)
         │
         ▼
[BƯỚC 1] BRAND RESEARCH & VISUAL IDENTITY
  • Claude phân tích ảnh sản phẩm (màu sắc, chất liệu, phong cách)
  • Research brand positioning (luxury / streetwear / minimalist / …)
  • Xác định target audience & mood board reference
  • Output: Brand Brief JSON
         │
         ▼
[BƯỚC 2] PROMPT ENGINEERING
  • Tạo 5–10 prompt variants per visual style:
      - Studio clean white
      - Outdoor lifestyle
      - Urban street
      - Editorial magazine
      - Golden hour / moody
  • Mỗi prompt gồm: subject + environment + lighting + camera + mood
  • Output: prompts.json (danh sách prompt được đánh số)
         │
         ▼
[BƯỚC 3] MASS IMAGE GENERATION (Higgsfield)
  • Gọi Higgsfield API với từng prompt (batch 10–20 ảnh)
  • Lưu toàn bộ ảnh vào /output/images/raw/
  • Ghi log generation_log.json (prompt ↔ file)
         │
         ▼
[BƯỚC 4] AI IMAGE EVALUATION & SELECTION
  • Claude đọc từng ảnh (vision), chấm điểm 1–10 theo:
      - Brand alignment (30%)
      - Composition & aesthetics (30%)
      - Product visibility (25%)
      - Marketability / scroll-stop power (15%)
  • Chọn top 3–5 ảnh / style
  • Output: selected_images.json + /output/images/selected/
         │
         ▼
[BƯỚC 5] VIDEO GENERATION (Kling 3.0)
  • Đẩy từng ảnh đã chọn vào Kling 3.0 API
  • Motion settings: slow zoom / parallax / runway walk (tùy style)
  • Output: /output/videos/
         │
         ▼
[BƯỚC 6] FINAL PACKAGING
  • Tạo campaign_report.md:
      - Danh sách ảnh + video + prompt tương ứng
      - Gợi ý caption / hashtag cho từng platform
      - Gợi ý A/B test pair (2 ảnh cùng style khác góc)
  • Zip toàn bộ output → campaign_<brand>_<date>.zip
```

---

## 4. Chi tiết từng bước

### Bước 1 – Brand Research

**Trigger:** Agent nhận ảnh sản phẩm + instruction từ user.

**Claude thực hiện:**
```
- Dùng vision để đọc ảnh: màu chủ đạo, texture, silhouette
- Gọi web_search (nếu có) hoặc dùng kiến thức nội tại:
    + Xác định phong cách: luxury / casual / athleisure / ...
    + Xác định demographic: Gen Z / Millennial / Premium adult
- Viết brand_brief.json
```

**Output mẫu (`brand_brief.json`):**
```json
{
  "brand_name": "Right Hip Fashion",
  "style_category": "urban-streetwear",
  "color_palette": ["#1a1a2e", "#e94560", "#f5f5f5"],
  "target_audience": "Gen Z, 18-28, fashion-forward",
  "mood": ["edgy", "confident", "urban"],
  "visual_references": ["Supreme SS24", "Adidas Originals editorial"],
  "avoid": ["overly formal", "corporate look"]
}
```

---

### Bước 2 – Prompt Engineering

**Cấu trúc prompt chuẩn cho Higgsfield:**
```
[SUBJECT]: [mô tả sản phẩm chi tiết], worn by [model description],
[ENVIRONMENT]: [location/background],
[LIGHTING]: [ánh sáng],
[CAMERA]: [góc chụp, lens],
[STYLE]: [phong cách hình ảnh],
[MOOD]: [cảm xúc tổng thể],
[QUALITY TAGS]: ultra-realistic, 8K, fashion editorial, sharp details
```

**Ví dụ prompt thực tế:**
```
Black oversized bomber jacket with embroidered logo patch, worn by a confident young woman,
urban rooftop at dusk with city lights blurring in background,
warm golden-hour backlight with subtle neon rim light,
shot on Sony A7R5 with 85mm f/1.4, slight low angle,
high-fashion editorial style,
bold and empowered mood,
ultra-realistic, 8K, sharp fabric details, magazine cover quality
```

---

### Bước 3 – Image Generation

**Higgsfield API params chuẩn:**
```json
{
  "model": "higgsfield-fashion-v2",
  "prompt": "<generated_prompt>",
  "negative_prompt": "blurry, low quality, distorted face, wrong anatomy, watermark",
  "width": 1080,
  "height": 1350,
  "steps": 30,
  "cfg_scale": 7.5,
  "seed": -1,
  "num_images": 4
}
```

**Batch strategy:** Chạy 5 prompt × 4 ảnh = 20 ảnh / round. Agent tự retry nếu API fail.

---

### Bước 4 – Image Evaluation

**Scoring rubric (Claude Vision):**

| Tiêu chí               | Trọng số | Mô tả                                              |
|------------------------|----------|----------------------------------------------------|
| Brand alignment        | 30%      | Màu sắc, mood, style khớp brand brief             |
| Composition            | 30%      | Rule of thirds, visual hierarchy, framing          |
| Product visibility     | 25%      | Sản phẩm rõ ràng, không bị che khuất              |
| Scroll-stop power      | 15%      | Khả năng thu hút ánh nhìn trên feed social        |

**Threshold:** Chỉ chọn ảnh có score ≥ 7.0/10.

---

### Bước 5 – Video Generation

**Kling 3.0 API params chuẩn:**
```json
{
  "model": "kling-3.0",
  "image_url": "<selected_image_path>",
  "motion_type": "slow_zoom_in",
  "duration": 5,
  "fps": 24,
  "resolution": "1080x1350",
  "motion_strength": 0.6,
  "camera_movement": "subtle_parallax"
}
```

**Motion presets theo style:**
- Studio clean → `subtle_zoom` + strength 0.3
- Outdoor lifestyle → `parallax` + strength 0.5
- Urban street → `handheld_shake` + strength 0.4
- Editorial → `slow_dolly` + strength 0.4

---

### Bước 6 – Final Packaging

**campaign_report.md template:**
```markdown
# Campaign Report – [Brand] – [Date]

## Selected Assets
| # | File | Style | Score | Prompt |
|---|------|-------|-------|--------|
| 1 | img_001.jpg | Urban street | 8.7 | ... |
...

## Video Assets
| # | Video File | Source Image | Motion | Duration |
|---|------------|--------------|--------|---------|

## Platform Recommendations
- **TikTok:** Use videos 1, 3 (most dynamic motion)
- **Instagram Feed:** Use images 2, 4 (best composition)
- **Instagram Story:** Crop images to 9:16

## A/B Test Pairs
- Pair A vs B: Same product, different lighting mood
- Pair C vs D: Studio vs outdoor background

## Suggested Captions
[Style: Urban Street]
"Your city. Your rules. 🖤 #StreetFashion #OOTD"
```

---

## 5. Error Handling & Retry Logic

| Lỗi                          | Hành động                                          |
|------------------------------|----------------------------------------------------|
| Higgsfield API timeout       | Retry 3 lần, backoff 5s/10s/20s                    |
| Ảnh generate bị distorted    | Re-generate với seed mới + tăng cfg_scale lên 8.5  |
| Không ảnh nào đạt score ≥7   | Refine top 3 prompt và generate lại round 2        |
| Kling API fail               | Log lỗi, skip video, vẫn deliver ảnh               |
| Claude vision không đọc được | Fallback: chọn ngẫu nhiên top 5, flag for review   |

---

## 6. Chi phí ước tính / campaign

| Dịch vụ        | Đơn vị          | Số lượng  | Ước tính    |
|----------------|-----------------|-----------|-------------|
| Claude API     | ~$0.003/1K token| ~100K tokens | ~$0.30   |
| Higgsfield     | ~$0.05/image    | 20 images | ~$1.00      |
| Kling 3.0      | ~$0.15/video    | 5 videos  | ~$0.75      |
| **Tổng**       |                 |           | **~$2.05**  |

So với thuê photographer: 1 buổi chụp = $200–$500+.

---

## 7. KPIs đo lường thành công

- Time-to-campaign: < 20 phút
- Image selection rate: ≥ 25% ảnh đạt threshold 7/10
- Campaign output: ≥ 3 ảnh + ≥ 3 video / campaign
- Re-run rate: < 20% campaign cần chạy lại

---

## 8. Mở rộng (Roadmap)

| Phase | Tính năng                                      | ETA     |
|-------|------------------------------------------------|---------|
| v1.0  | Single product, 5 styles, basic video          | Now     |
| v1.5  | Multi-product batch, custom brand voice        | Q3 2026 |
| v2.0  | Auto-post to TikTok/IG, A/B analytics loop     | Q4 2026 |
| v3.0  | Real-time trend injection (trending sounds/hashtags) | 2027 |
