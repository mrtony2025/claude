import os
import base64
import json
from pathlib import Path
import anthropic


class ClaudeVisionClient:
    MODEL = "claude-sonnet-4-6"

    def __init__(self, api_key: str | None = None):
        self._client = anthropic.Anthropic(api_key=api_key or os.environ["ANTHROPIC_API_KEY"])

    def analyze_image(self, image_path: str, prompt: str) -> str:
        image_data = base64.standard_b64encode(Path(image_path).read_bytes()).decode()
        suffix = Path(image_path).suffix.lstrip(".").lower()
        media_type = f"image/{'jpeg' if suffix in ('jpg', 'jpeg') else suffix}"

        message = self._client.messages.create(
            model=self.MODEL,
            max_tokens=2048,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": media_type,
                                "data": image_data,
                            },
                        },
                        {"type": "text", "text": prompt},
                    ],
                }
            ],
        )
        return message.content[0].text

    def analyze_image_as_json(self, image_path: str, prompt: str) -> dict:
        raw = self.analyze_image(image_path, prompt)
        start = raw.find("{")
        end = raw.rfind("}") + 1
        return json.loads(raw[start:end])

    def complete(self, prompt: str, system: str | None = None) -> str:
        kwargs: dict = {
            "model": self.MODEL,
            "max_tokens": 4096,
            "messages": [{"role": "user", "content": prompt}],
        }
        if system:
            kwargs["system"] = system
        message = self._client.messages.create(**kwargs)
        return message.content[0].text

    def complete_as_json(self, prompt: str, system: str | None = None) -> dict:
        raw = self.complete(prompt, system)
        start = raw.find("{")
        end = raw.rfind("}") + 1
        return json.loads(raw[start:end])
