"""The only place that sends requests to the Dacite backend."""
from typing import Any

import httpx2

from Core.Service.Security.Auth.Auth import Auth


class APIClient:
    def __init__(self, http: httpx2.Client, auth: Auth) -> None:
        self._http = http
        self._auth = auth

    def get(self, path: str, *, private: bool = True) -> Any:
        return self._request("GET", path, private=private)

    def post(self, path: str, body: dict | None = None, *, private: bool = True) -> Any:
        return self._request("POST", path, body, private=private)

    def put(self, path: str, body: dict | None = None, *, private: bool = True) -> Any:
        return self._request("PUT", path, body, private=private)

    def delete(self, path: str, *, private: bool = True) -> Any:
        return self._request("DELETE", path, private=private)

    def _request(self, method: str, path: str, body: dict | None = None, *, private: bool) -> Any:
        headers = self._auth.header() if private else None
        res = self._http.request(method, path, json=body, headers=headers)
        # TODO(Adit): turn failures into messages the AI can read (ToolError / ResourceError).
        res.raise_for_status()
        return res.json()
