BRAND_RESEARCH_PROMPT = """Analyze this fashion product image and return a JSON object with the following structure.
Return ONLY valid JSON — no markdown, no explanation, no code fences.

{
  "brand_name": "<inferred brand name or 'Unknown'>",
  "style_category": "<one of: luxury | streetwear | casual | athletic | minimalist | bohemian | editorial>",
  "color_palette": ["<hex1>", "<hex2>", "<hex3>"],
  "target_audience": "<1-line description of ideal customer>",
  "mood": ["<adj1>", "<adj2>", "<adj3>"],
  "visual_references": ["<brand or campaign name that shares a similar aesthetic>"],
  "avoid": ["<visual element to avoid in generated content>"],
  "recommended_styles": [
    {
      "name": "<style_slug e.g. urban_street>",
      "display_name": "<Human readable name>",
      "description": "<1-line description of what this visual style looks like>"
    }
  ]
}

Include exactly 5 recommended_styles that best suit this product for social media marketing.
Infer everything from the image — color, silhouette, material, likely brand positioning."""
