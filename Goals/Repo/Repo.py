"""Backend endpoints for goals."""
from typing import Any

from Core.Service.APIClient import APIClient


class GoalsRepo:
    def __init__(self, client: APIClient) -> None:
        self._client = client

    def get_all(self) -> list[dict[str, Any]]:
        return self._client.get("goals/getall")
