IMAGE_PROMPT_TEMPLATE = """{product_description}, worn by {model_description}, \
{environment}, {lighting}, shot on {camera}, {visual_style}, \
{mood} mood, ultra-realistic, 8K resolution, fashion editorial quality, \
sharp fabric details, no watermark, no text overlay"""

NEGATIVE_PROMPT = (
    "blurry, low quality, distorted limbs, wrong anatomy, extra fingers, "
    "watermark, logo overlay, jpeg artifacts, overexposed, underexposed, "
    "wrong product color, missing product, generic stock photo feel"
)

STYLE_ENVIRONMENTS: dict[str, dict[str, str]] = {
    "studio_clean": {
        "environment": "seamless white studio backdrop, clean minimalist set",
        "lighting": "soft diffused key light with subtle fill, professional studio lighting",
        "camera": "Sony A7R5 with 85mm f/1.4, eye-level angle",
        "visual_style": "clean product-focused editorial",
    },
    "outdoor_lifestyle": {
        "environment": "sun-drenched urban park, lush greenery, golden afternoon light",
        "lighting": "natural golden hour sunlight, warm shadows",
        "camera": "Canon R5 with 50mm f/1.8, slight low angle",
        "visual_style": "fresh lifestyle photography",
    },
    "urban_street": {
        "environment": "gritty city alley with brick walls, urban rooftop at dusk, neon signs",
        "lighting": "mixed street lights with neon accent, cinematic contrast",
        "camera": "Sony A7III with 35mm f/2, handheld perspective",
        "visual_style": "high-contrast street editorial",
    },
    "editorial_magazine": {
        "environment": "minimalist architectural space, clean concrete or marble surface",
        "lighting": "dramatic directional light with deep shadows, fashion week editorial",
        "camera": "Hasselblad X2D with 90mm lens, slight overhead angle",
        "visual_style": "Vogue-style luxury editorial",
    },
    "golden_hour": {
        "environment": "rooftop terrace or open field, warm sunset horizon in background",
        "lighting": "rich golden backlight, lens flare, warm orange tones",
        "camera": "Canon 5D Mark IV with 85mm f/1.2, slight backlit",
        "visual_style": "cinematic moody lifestyle",
    },
}


def build_image_prompt(
    product_description: str,
    model_description: str,
    mood: str,
    style_name: str,
) -> tuple[str, str]:
    env = STYLE_ENVIRONMENTS.get(style_name, STYLE_ENVIRONMENTS["editorial_magazine"])
    prompt = IMAGE_PROMPT_TEMPLATE.format(
        product_description=product_description,
        model_description=model_description,
        environment=env["environment"],
        lighting=env["lighting"],
        camera=env["camera"],
        visual_style=env["visual_style"],
        mood=mood,
    )
    return prompt, NEGATIVE_PROMPT
