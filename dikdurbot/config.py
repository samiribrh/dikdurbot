from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv
import os

# Load .env once, at package import time
_env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(_env_path, override=False)

def _as_int(value: str | None, default: int) -> int:
    try:
        return int(str(value).strip())
    except Exception:
        return default

@dataclass(frozen=True, slots=True)
class Config:
    api_token: str
    default_interval_min: int

    @classmethod
    def from_env(cls) -> "Config":
        token = os.getenv("TELEGRAM_BOT_TOKEN", "")
        if not token:
            raise RuntimeError(
                "TELEGRAM_BOT_TOKEN is missing. Put it in .env (see .env.example)"
            )
        return cls(
            api_token=token,
            default_interval_min=_as_int(os.getenv("DEFAULT_INTERVAL_MIN"), 30),
        )
