import os
from pathlib import Path
from dataclasses import dataclass, field


@dataclass
class Settings:
    anthropic_api_key: str = field(default_factory=lambda: os.environ.get("ANTHROPIC_API_KEY", ""))
    output_dir: Path = field(default_factory=lambda: Path(os.environ.get("OUTPUT_DIR", "./output")))
    score_threshold: float = field(default_factory=lambda: float(os.environ.get("SCORE_THRESHOLD", "7.0")))

    def validate(self):
        if not self.anthropic_api_key:
            raise EnvironmentError(
                "Missing required environment variable: ANTHROPIC_API_KEY\n"
                "Set it in your shell: export ANTHROPIC_API_KEY=sk-ant-...\n"
                "Note: Computer Use (Opus 4.7) must be enabled on your account."
            )
        return self


settings = Settings()
