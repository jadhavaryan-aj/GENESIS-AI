from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="BRAIN_", env_file=".env", extra="ignore"
    )
    root: Path = Path(__file__).resolve().parents[1]
    name: str = Field("GENESIS AI", pattern=r"^[\w .-]{1,50}$")
    provider: str = Field("mock", pattern="^(mock|ollama)$")
    model: str = Field("", max_length=100)
    endpoint: str = Field(
        "http://127.0.0.1:11434", pattern=r"^http://127\.0\.0\.1:[0-9]{1,5}$"
    )
    retries: int = Field(1, ge=0, le=3)
    timeout: int = Field(20, ge=1, le=120)
    context_limit: int = Field(3600, ge=100, le=16000)
    weights: dict[str, float] = {
        "keyword": 0.65,
        "trust": 0.15,
        "metadata": 0.1,
        "related": 0.1,
    }
    rubric: dict[str, int] | None = None
    threshold: int = Field(80, ge=0, le=100)
