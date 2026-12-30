"""Turns the refresh token into access tokens and builds the Authorization header."""
import httpx2

from Core.ErrorModel import ErrorModel
from Core.Service.Exceptions.Exceptions import APIError, raise_for_error


class Auth:
    def __init__(self, http: httpx2.Client, refresh_token: str) -> None:
        self._http = http
        self._refresh_token = refresh_token
        self._access_token: str | None = None

    def reset_access_token(self) -> None:
        """Forget the token, so the next `header()` fetches a new one."""
        self._access_token = None

    def header(self) -> dict[str, str]:
        if self._access_token is None:
            self._access_token = self._fetch_access_token()
        return self._bearer(self._access_token)

    def _fetch_access_token(self) -> str:
        if not self._refresh_token:
            error = ErrorModel(code="unauthorized", message="REFRESH_TOKEN is not set in .env.development")
            raise APIError(error)
        res = self._http.post("users/get", headers=self._bearer(self._refresh_token))
        raise_for_error(res)
        return res.json()["access_token"]

    @staticmethod
    def _bearer(token: str) -> dict[str, str]:
        return {"Authorization": f"Bearer {token}"}
