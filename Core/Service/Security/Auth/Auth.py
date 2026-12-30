"""Turns the refresh token into access tokens and builds the Authorization header."""
import httpx2


class Auth:
    def __init__(self, http: httpx2.Client, refresh_token: str) -> None:
        self._http = http
        self._refresh_token = refresh_token
        self._access_token: str | None = None

    def header(self) -> dict[str, str]:
        # TODO(Adit): access tokens last 1 hour. On a 401, forget this one and retry once.
        if self._access_token is None:
            self._access_token = self._fetch_access_token()
        return self._bearer(self._access_token)

    def _fetch_access_token(self) -> str:
        if not self._refresh_token:
            raise RuntimeError("REFRESH_TOKEN is not set. Add it to .env.development.")
        res = self._http.post("users/get", headers=self._bearer(self._refresh_token))
        res.raise_for_status()
        return res.json()["access_token"]

    @staticmethod
    def _bearer(token: str) -> dict[str, str]:
        return {"Authorization": f"Bearer {token}"}
