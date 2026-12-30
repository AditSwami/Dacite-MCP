"""Backend endpoints for the inbox."""
from typing import Any

from Core.APIClient import APIClient


class InboxAPI:
    def __init__(self, client: APIClient) -> None:
        self._client = client

    def get_all(self) -> list[dict[str, Any]]:
        return self._client.get("inbox/getAll")

    def create(self, body: dict[str, Any]) -> dict[str, Any]:
        return self._client.post("inbox/create", body)

    def update(self, body: dict[str, Any]) -> dict[str, Any]:
        return self._client.put("inbox/update", body)

    def delete(self, message_id: int) -> bool:
        return self._client.delete(f"inbox/delete/{message_id}")
