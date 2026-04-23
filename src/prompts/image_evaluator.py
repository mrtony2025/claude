IMAGE_EVAL_PROMPT = """You are a professional fashion art director evaluating AI-generated marketing images.
Score this image on the following criteria for brand: {brand_name} (style: {style_category}, mood: {mood}).

Return ONLY valid JSON — no markdown, no explanation.

{{
  "image_path": "{image_path}",
  "scores": {{
    "brand_alignment": <1-10, does it match the brand style, color and mood?>,
    "composition": <1-10, rule of thirds, visual hierarchy, framing quality>,
    "product_visibility": <1-10, is the fashion item clearly and attractively showcased?>,
    "scroll_stop_power": <1-10, would this stop someone scrolling on Instagram/TikTok?>
  }},
  "weighted_total": <computed below>,
  "recommendation": "<SELECT or SKIP>",
  "notes": "<one-line observation about the strongest or weakest aspect>"
}}

Scoring weights:
- brand_alignment:    30%
- composition:        30%
- product_visibility: 25%
- scroll_stop_power:  15%

Compute weighted_total = (brand_alignment*0.30) + (composition*0.30) + (product_visibility*0.25) + (scroll_stop_power*0.15).
Set recommendation to SELECT if weighted_total >= {threshold}, otherwise SKIP."""


def compute_weighted_score(scores: dict) -> float:
    return (
        scores["brand_alignment"] * 0.30
        + scores["composition"] * 0.30
        + scores["product_visibility"] * 0.25
        + scores["scroll_stop_power"] * 0.15
    )
