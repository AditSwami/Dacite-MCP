"""The error shape this server sends to its client, mirroring the backend's error body."""
from typing import Any

from pydantic import BaseModel


class ErrorDetail(BaseModel):
    field: str
    message: str


class ErrorModel(BaseModel):
    code: str
    message: str
    status_code: int | None = None  # None when the backend never answered
    details: list[ErrorDetail] | None = None

    @classmethod
    def from_response(cls, status_code: int, body: Any) -> "ErrorModel":
        """Map `{"error": {code, message, details}}`, or FastAPI's `{"detail": ...}`."""
        body = body if isinstance(body, dict) else {}
        if isinstance(body.get("error"), dict):
            return cls(status_code=status_code, **body["error"])
        # Unknown routes and wrong methods use FastAPI's own shape.
        message = str(body.get("detail") or "The backend returned an error")
        return cls(code="http_error", message=message, status_code=status_code)
