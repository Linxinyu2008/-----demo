from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    deepseek_api_key: str | None = Field(default=None, repr=False)
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-v4-pro"
    deepseek_thinking_enabled: bool = True
    deepseek_reasoning_effort: str = "high"
    data_analyst_api_url: str = "http://127.0.0.1:8000"
    data_analyst_storage_dir: Path = Path(".data")
    max_upload_bytes: int = 50 * 1024 * 1024
    max_agent_steps: int = 50
    max_identical_tool_calls: int = 1

    @property
    def api_key_configured(self) -> bool:
        return bool(self.deepseek_api_key and self.deepseek_api_key.strip())


@lru_cache
def get_settings() -> Settings:
    return Settings()

