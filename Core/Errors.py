"""The error shape sent to the client, and how backend failures become it."""
from collections.abc import Callable
from functools import wraps
from typing import Any

import httpx2
from mcp import MCPError
from mcp_types import INTERNAL_ERROR, CallToolResult, TextContent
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


class APIError(Exception):
    def __init__(self, error: ErrorModel) -> None:
        super().__init__(error.message)
        self.error = error


def raise_for_error(res: httpx2.Response) -> None:
    if res.is_success:
        return
    try:
        body = res.json()
    except ValueError:  # not JSON, such as a proxy's HTML page
        body = None
    raise APIError(ErrorModel.from_response(res.status_code, body))


def tool_errors(func: Callable[..., Any]) -> Callable[..., Any]:
    """Put under `@mcp.tool()`: an APIError becomes a failed result holding the JSON."""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        try:
            return func(*args, **kwargs)
        except APIError as exc:
            data = exc.error.model_dump()
            text = TextContent(type="text", text=exc.error.model_dump_json())
            return CallToolResult(is_error=True, content=[text], structured_content=data)

    return wrapper


def resource_errors(func: Callable[..., Any]) -> Callable[..., Any]:
    """Put under `@mcp.resource()`: an APIError becomes a protocol error with the JSON in `data`."""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        try:
            return func(*args, **kwargs)
        except APIError as exc:
            raise MCPError(INTERNAL_ERROR, exc.error.message, exc.error.model_dump()) from exc

    return wrapper
