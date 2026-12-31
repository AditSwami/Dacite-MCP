"""The only place that sends requests to the Dacite backend."""
from typing import Any

import httpx2

from Core.Auth import Auth
from Core.Errors import APIError, ErrorModel, raise_for_error


class APIClient:
    def __init__(self, http: httpx2.Client, auth: Auth) -> None:
        self._http = http
        self._auth = auth

    def get(self, path: str, *, params: dict | None = None, private: bool = True) -> Any:
        return self._request("GET", path, params=params, private=private)

    def post(self, path: str, body: dict | None = None, *, private: bool = True) -> Any:
        return self._request("POST", path, body, private=private)

    def put(self, path: str, body: dict | None = None, *, private: bool = True) -> Any:
        return self._request("PUT", path, body, private=private)

    def delete(self, path: str, *, private: bool = True) -> Any:
        return self._request("DELETE", path, private=private)

    def _request(
        self, method: str, path: str, body: dict | None = None, *, params: dict | None = None, private: bool
    ) -> Any:
        try:
            res = self._send(method, path, body, params, private)
            if private and res.status_code == 401:
                # The access token expired: get a new one and try once more.
                self._auth.reset_access_token()
                res = self._send(method, path, body, params, private)
        except httpx2.RequestError as exc:
            error = ErrorModel(code="backend_unreachable", message="Can't reach the Dacite server")
            raise APIError(error) from exc
        raise_for_error(res)
        return res.json()

    def _send(
        self, method: str, path: str, body: dict | None, params: dict | None, private: bool
    ) -> httpx2.Response:
        headers = self._auth.header() if private else None
        return self._http.request(method, path, json=body, params=params, headers=headers)
