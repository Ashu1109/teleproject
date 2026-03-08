from __future__ import annotations

from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings


class Config(BaseSettings):
    """Application configuration loaded from environment variables."""

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "frozen": True}

    # Telegram
    telegram_bot_token: SecretStr

    # OpenAI (for Whisper STT)
    openai_api_key: SecretStr

    # OpenRouter (for Claude task extraction)
    openrouter_api_key: SecretStr
    openrouter_base_url: str = "https://openrouter.ai/api/v1"

    # Models
    whisper_model: str = "whisper-1"
    task_extraction_model: str = "anthropic/claude-sonnet-4"

    # Database (PostgreSQL via Docker)
    database_url: str = "postgresql://calldesk:calldesk_dev@localhost:5432/calldesk"

    # Audio
    audio_temp_dir: str = "data/audio_temp"
    max_audio_size_mb: int = 50
    supported_audio_formats: tuple[str, ...] = ("ogg", "mp3", "m4a", "wav", "opus", "oga")

    # Retry
    max_retries: int = 3
    retry_base_delay: float = 1.0
    retry_max_delay: float = 60.0

    # Admin
    admin_user_ids: str = ""

    @property
    def admin_ids(self) -> frozenset[int]:
        if not self.admin_user_ids:
            return frozenset()
        return frozenset(int(uid.strip()) for uid in self.admin_user_ids.split(",") if uid.strip())

    @property
    def temp_dir(self) -> Path:
        return Path(self.audio_temp_dir)

    @property
    def max_audio_bytes(self) -> int:
        return self.max_audio_size_mb * 1024 * 1024


def load_config() -> Config:
    """Load and validate configuration from environment."""
    return Config()  # type: ignore[call-arg]
