"""Backend endpoint for the health check."""
from typing import Any

from Core.Service.APIClient import APIClient


class HealthRepo:
    def __init__(self, client: APIClient) -> None:
        self._client = client

    def check(self) -> Any:
        return self._client.get("", private=False)
