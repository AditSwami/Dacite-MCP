"""Signs a short-lived backend token for the current user and builds the Authorization header."""
from collections.abc import Callable
from datetime import datetime, timedelta, timezone
from pathlib import Path

import jwt

from Core.Errors import APIError, ErrorModel

TOKEN_LIFETIME = timedelta(minutes=5)


class Auth:
    def __init__(self, private_key_file: Path, user_id: Callable[[], str | None]) -> None:
        self._private_key_file = private_key_file
        self._user_id = user_id  # asked on every call, because each request may be another user
        self._private_key: str | None = None

    def header(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self._sign()}"}

    def _sign(self) -> str:
        """The backend checks this with our public key. `aud` tells it the caller is MCP."""
        user_id = self._user_id()
        if not user_id:
            raise _unauthorized("No user: set DACITE_UID in .env.development, or sign in over HTTP")
        payload = {
            "sub": user_id,
            "aud": "mcp",
            "type": "access",
            "exp": datetime.now(timezone.utc) + TOKEN_LIFETIME,
        }
        return jwt.encode(payload, self._load_key(), algorithm="RS256")

    def _load_key(self) -> str:
        if self._private_key is None:
            if not self._private_key_file.is_file():
                raise _unauthorized(f"Private key not found: {self._private_key_file.name}")
            self._private_key = self._private_key_file.read_text()
        return self._private_key


def _unauthorized(message: str) -> APIError:
    return APIError(ErrorModel(code="unauthorized", message=message))
