import os
from pathlib import Path
from dataclasses import dataclass, field


@dataclass
class Settings:
    anthropic_api_key: str = field(default_factory=lambda: os.environ.get("ANTHROPIC_API_KEY", ""))
    higgsfield_api_key: str = field(default_factory=lambda: os.environ.get("HIGGSFIELD_API_KEY", ""))
    kling_api_key: str = field(default_factory=lambda: os.environ.get("KLING_API_KEY", ""))
    output_dir: Path = field(default_factory=lambda: Path(os.environ.get("OUTPUT_DIR", "./output")))
    score_threshold: float = field(default_factory=lambda: float(os.environ.get("SCORE_THRESHOLD", "7.0")))
    images_per_style: int = field(default_factory=lambda: int(os.environ.get("MAX_IMAGES_PER_STYLE", "4")))

    def validate(self):
        missing = []
        if not self.anthropic_api_key:
            missing.append("ANTHROPIC_API_KEY")
        if not self.higgsfield_api_key:
            missing.append("HIGGSFIELD_API_KEY")
        if not self.kling_api_key:
            missing.append("KLING_API_KEY")
        if missing:
            raise EnvironmentError(
                f"Missing required environment variables: {', '.join(missing)}\n"
                "Set them in your shell or a .env file."
            )
        return self


settings = Settings()
