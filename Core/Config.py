"""Settings read once at startup, from the environment or `.env.development`."""
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

# Full paths, because a host may start the server from any folder.
ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = ROOT / ".env.development"


@dataclass(frozen=True)
class Config:
    base_url: str
    private_key_file: Path  # signs the tokens the backend accepts
    user_id: str  # stdio only: who the server acts as
    authkit_url: str  # HTTP only: who signs users in
    mcp_url: str  # HTTP only: this server's public address
    host: str


def load_config() -> Config:
    load_dotenv(ENV_FILE)
    domain = os.getenv("AUTHKIT_DOMAIN", "").strip().rstrip("/")
    if domain and "://" not in domain:
        domain = f"https://{domain}"
    return Config(
        base_url=os.getenv("BASE_URL", "http://127.0.0.1:8000"),
        private_key_file=Path(os.getenv("MCP_PRIVATE_KEY_FILE", ROOT / "mcp_private.pem")),
        user_id=os.getenv("DACITE_UID", ""),
        authkit_url=domain,
        mcp_url=os.getenv("MCP_URL", "http://127.0.0.1:8001/mcp"),
        host=os.getenv("MCP_HOST", "127.0.0.1")
    )
