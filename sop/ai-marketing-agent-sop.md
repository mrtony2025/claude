# SOP: AI Marketing Agent – Fashion Content Campaign
**Version:** 2.0 | **Date:** 2026-04-23 | **Owner:** AI Worker Team
**Architecture:** Claude Computer Use (không cần Higgsfield/Kling API riêng)

---

## 1. Mục tiêu

Tự động hóa toàn bộ quy trình tạo content marketing thời trang (ảnh + video) từ một tấm ảnh sản phẩm.  
Agent **điều khiển browser như người thật** — mở Higgsfield.ai, gõ prompt, click generate, chọn ảnh, rồi sang Kling để tạo video.

**Thời gian chạy:** 10–20 phút hoàn toàn tự động.  
**Đầu vào:** 1–6 ảnh sản phẩm gốc + tên collection (tùy chọn).  
**Đầu ra:** Thư mục ảnh + video sẵn đăng TikTok / Instagram / Facebook.

---

## 2. Kiến trúc thực tế (từ video demo)

```
┌─────────────────────────────────────────────────────────┐
│                  CLAUDE COMPUTER USE                    │
│  (Claude Opus 4.7 + computer_20250124 tool)             │
│                                                         │
│  Nhận screenshot → Quyết định action → Thực thi        │
│  click / type / scroll / screenshot / key               │
└────────────────────────┬────────────────────────────────┘
                         │ điều khiển browser
          ┌──────────────┼──────────────┐
          ▼              ▼              ▼
   higgsfield.ai     kling.ai    local filesystem
   (Image Gen)       (Video)     (download ảnh/video)
```

**Điểm mấu chốt từ log Computer Use trong video:**
- `"Triple-clicked at (295, 770)"` → chọn toàn bộ text prompt cũ để ghi đè
- `"Typed 'TaiOn, full body shot…'"` → Claude tự gõ prompt chi tiết
- `"Successfully captured screenshot of region…"` → tự chụp màn hình để đánh giá ảnh
- Character **"TaiOn"** đã được preset sẵn trên Higgsfield (không cần tạo model mới mỗi lần)
- Higgsfield plan: **Nano Banana Pro** — 24 generations song song + Boost Speed

---

## 3. Quy trình chuẩn (SOP Flow v2)

```
[INPUT]
  └─ Ảnh sản phẩm + instruction của user
  └─ "Tạo cho mình một chiến dịch chụp ảnh hoàn chỉnh cho tất cả những sản phẩm này"
         │
         ▼
[BƯỚC 1] AGENT KHỞI TẠO & BRAND RESEARCH
  • Claude nhận ảnh, phân tích visual identity (vision)
  • Set character mặc định ("TaiOn" hoặc character phù hợp brand)
  • Xác định: màu sắc chủ đạo, phong cách, target audience
  • Output: brand_brief nội bộ (không lưu file)
         │
         ▼
[BƯỚC 2] VIẾT PROMPT CHI TIẾT
  • Claude tự viết prompt dài, chuyên nghiệp cho mỗi style:
      - Subject: character name + full body shot + outfit description
      - Environment: studio / outdoor / urban / editorial
      - Lighting: golden hour / softbox / neon...
      - Camera: Sony A7R5 85mm / Hasselblad...
      - Mood & quality tags
  • Output: danh sách 3–5 prompts (trong memory của agent)
         │
         ▼
[BƯỚC 3] MỞ HIGGSFIELD & GENERATE ẢNH
  • Computer Use: navigate đến higgsfield.ai
  • Chọn character preset ("TaiOn")
  • Triple-click prompt field → gõ prompt đã soạn
  • Bật Boost Speed, set 24 generations
  • Click Generate → đợi (~2–4 phút)
  • Screenshot toàn bộ kết quả
         │
         ▼
[BƯỚC 4] TỰ ĐÁNH GIÁ & CHỌN ẢNH
  • Claude vision phân tích screenshot lưới ảnh
  • Chọn top ảnh dựa trên:
      - Brand alignment, composition, product visibility, scroll-stop power
  • Computer Use: click từng ảnh → download về máy
  • Lặp lại cho style tiếp theo nếu cần
         │
         ▼
[BƯỚC 5] GENERATE VIDEO (Kling 3.0)
  • Computer Use: navigate đến kling.ai hoặc Cinema Studio 3.0
  • Upload từng ảnh đã chọn
  • Chọn motion preset phù hợp style
  • Generate → download video
         │
         ▼
[BƯỚC 6] HOÀN THÀNH
  • Tất cả ảnh + video đã download về thư mục local
  • Agent báo cáo: số lượng ảnh, video, thời gian chạy
  • Sẵn sàng đăng social
```

---

## 4. Chi tiết từng bước

### Bước 1 – Brand Research & Character Setup

**System prompt nội dung:**
```
You are a professional fashion marketing agent. Your job is to:
1. Analyze product images using your vision capability
2. Research the brand's visual identity
3. Write detailed, high-quality prompts for Higgsfield
4. Navigate web interfaces to generate images and videos
5. Evaluate outputs and download the best results

You have access to a computer tool to control the browser.
Always work methodically and verify each action was successful via screenshot.
```

**Character "TaiOn" preset (ví dụ thực tế từ video):**
- Nam, kính mắt, tóc dài, phong cách editorial/streetwear
- Đã được lưu sẵn trên Higgsfield account → chỉ cần chọn từ dropdown

**Brand brief output (internal):**
```json
{
  "collection": "Outfits 25aw",
  "style": "urban-editorial",
  "color_palette": ["muted tones", "plaid", "earth tones"],
  "key_pieces": ["plaid coat", "cargo pants", "beret", "vest"],
  "visual_reference": "Acne Studios SS25 editorial",
  "preferred_character": "TaiOn"
}
```

---

### Bước 2 – Prompt Engineering

**Cấu trúc prompt chuẩn cho Higgsfield (trích từ video):**
```
TaiOn, full body shot, wearing [outfit description],
[environment — e.g. "minimalist studio with seamless white backdrop"],
[lighting — e.g. "soft diffused window light with subtle shadow"],
[camera — e.g. "shot on Sony A7R5 85mm f/1.4"],
fashion editorial photography, sharp fabric texture, ultra-realistic,
8K resolution, magazine cover quality, no watermark
```

**Negative prompt chuẩn:**
```
blurry, low quality, extra limbs, distorted face, watermark,
wrong proportions, bad anatomy, overexposed, underexposed
```

**Ví dụ thực tế từ video (plaid coat outfit):**
```
TaiOn, full body shot, wearing an oversized beige plaid wool coat
with wide lapels over a cream turtleneck sweater and dark slim trousers,
clean minimal studio backdrop gradient from white to light grey,
professional softbox lighting setup, slight shadow on one side for depth,
shot on Hasselblad X2D 90mm lens, mid-angle eye-level,
high fashion editorial, Acne Studios aesthetic,
ultra-realistic 8K, sharp wool texture details
```

---

### Bước 3 – Higgsfield Interface (Computer Use)

**Sequence of Computer Use actions:**
```
1. screenshot()                           → verify current state
2. navigate("https://higgsfield.ai")     → open website
3. screenshot()                           → confirm page loaded
4. click(character_dropdown)             → open character selector
5. click("TaiOn")                        → select preset character
6. triple_click(prompt_field)            → select all existing text
7. type(generated_prompt)               → paste new prompt
8. click(negative_prompt_field)
9. triple_click(negative_prompt_field)
10. type(negative_prompt)
11. click(boost_speed_toggle)            → enable Boost Speed
12. set_value(count_slider, 24)          → 24 parallel generations
13. click(generate_button)
14. wait_and_screenshot(interval=30s)    → monitor progress
15. screenshot()                          → capture full results grid
```

**Higgsfield Plan cần thiết:**
- **Nano Banana Pro** (hoặc tương đương) — hỗ trợ 24 parallel generations + Boost Speed
- Không cần API key riêng — đăng nhập browser bình thường

---

### Bước 4 – Image Evaluation via Screenshot

**Claude phân tích screenshot lưới ảnh:**
```
Đây là screenshot kết quả từ Higgsfield. Phân tích từng ảnh và:
1. Đánh số từng ảnh (trái → phải, trên → dưới)
2. Chấm điểm mỗi ảnh 1-10 theo: brand fit, composition, product visibility
3. Liệt kê những ảnh đạt ≥7 điểm để download
4. Mô tả vị trí pixel gần đúng của từng ảnh cần click-download

Trả về JSON:
{
  "selected": [
    {"index": 3, "score": 8.5, "position": "row 1, col 3", "notes": "best lighting"},
    ...
  ],
  "skip": [1, 2, 5, ...]
}
```

**Download sequence:**
```
for each selected image:
    right_click(image_position)
    click("Save image as...")
    type(filename)   → e.g. "outfit_plaid_001.jpg"
    click("Save")
```

---

### Bước 5 – Kling 3.0 / Cinema Studio 3.0

**Computer Use sequence cho mỗi ảnh:**
```
1. navigate("https://kling.ai")
2. click("Image to Video")
3. click("Upload")  → upload ảnh đã chọn
4. select(motion_preset)  → "Slow zoom" / "Parallax" / "Cinematic"
5. set(duration, 5s)
6. set(quality, "4K")
7. click("Generate")
8. poll(every=15s)  → wait for completion
9. click("Download")
```

---

## 5. So sánh v1 (API) vs v2 (Computer Use)

| Tiêu chí          | v1 (API clients)              | v2 (Computer Use)                    |
|-------------------|-------------------------------|--------------------------------------|
| Setup             | Cần API key Higgsfield + Kling| Chỉ cần đăng nhập browser            |
| Giá               | Pay per API call              | Trả theo plan (Nano Banana Pro)      |
| Độ phức tạp code  | Phức tạp (custom clients)     | Đơn giản (1 agent loop)              |
| Linh hoạt         | Bị giới hạn bởi API           | Dùng được bất kỳ tính năng UI nào   |
| Debugging         | Khó (API errors)              | Dễ (screenshot mỗi bước)             |
| Ổn định           | Cao (API ít thay đổi)         | Trung bình (UI có thể thay đổi)      |
| **Phù hợp với**   | Scale lớn, production         | Demo nhanh, personal use, 1–5 runs/ngày |

---

## 6. Chi phí ước tính / campaign (v2)

| Dịch vụ              | Chi phí                          |
|----------------------|----------------------------------|
| Claude Opus 4.7      | ~$0.50–1.00 (tokens + CU steps) |
| Higgsfield Pro plan  | ~$30–50/tháng (unlimited trong plan) |
| Kling.ai             | ~$0.15/video × 5 = $0.75        |
| **Tổng / campaign**  | **~$1.25–1.75** (amortized)     |

---

## 7. Điều kiện tiên quyết

```
✅ Tài khoản Anthropic (Claude Opus 4.7 với Computer Use enabled)
✅ Tài khoản Higgsfield.ai (Nano Banana Pro plan)
✅ Tài khoản Kling.ai (hoặc Cinema Studio 3.0)
✅ Character "TaiOn" (hoặc character brand của bạn) đã setup sẵn
✅ Browser Chrome/Firefox đã đăng nhập cả 2 site
✅ Python + pyautogui + Pillow cài trên máy local
```

---

## 8. KPIs

| Metric                 | Target          |
|------------------------|-----------------|
| Time-to-campaign       | < 20 phút       |
| Images generated       | 24 / run        |
| Images selected        | ≥ 5 / run       |
| Videos created         | ≥ 3 / run       |
| Human intervention     | 0 (chỉ press Start) |
