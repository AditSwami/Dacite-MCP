"""Settings read once at startup, from the environment or `.env.development`."""
import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

# A full path, because a host may start the server from any folder.
ENV_FILE = Path(__file__).resolve().parents[1] / ".env.development"


@dataclass(frozen=True)
class Config:
    base_url: str
    refresh_token: str = field(repr=False)  # repr=False keeps the token out of logs


def load_config() -> Config:
    load_dotenv(ENV_FILE)
    return Config(
        base_url=os.getenv("BASE_URL", "http://127.0.0.1:8000"),
        refresh_token=os.getenv("REFRESH_TOKEN", ""),
    )
