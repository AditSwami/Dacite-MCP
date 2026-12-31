"""Checks the WorkOS AuthKit token that comes with each HTTP request."""
import anyio.to_thread
import jwt
from mcp.server.auth.provider import AccessToken, TokenVerifier


class WorkOSVerifier(TokenVerifier):
    def __init__(self, authkit_url: str, mcp_url: str) -> None:
        self._issuer = authkit_url
        self._audience = mcp_url  # the Resource Indicator set in WorkOS
        # WorkOS's public keys. The client caches them.
        self._keys = jwt.PyJWKClient(f"{authkit_url}/oauth2/jwks")

    async def verify_token(self, token: str) -> AccessToken | None:
        """None means refused, and the SDK answers 401."""
        try:
            # On a thread, because fetching the keys blocks.
            claims = await anyio.to_thread.run_sync(self._decode, token)
        except jwt.PyJWTError:
            return None
        if claims.get("sub_profile") == "ai_agent":  # not a person who signed in
            return None
        return AccessToken(
            token=token,
            client_id=claims.get("client_id", ""),
            scopes=claims.get("scope", "").split(),
            subject=claims["sub"],  # the Dacite user id, as the backend sent it to WorkOS
            expires_at=claims["exp"],
            resource=self._audience,
        )

    def _decode(self, token: str) -> dict:
        key = self._keys.get_signing_key_from_jwt(token).key
        return jwt.decode(
            token,
            key,
            algorithms=["RS256"],
            issuer=self._issuer,
            audience=self._audience,
            options={"require": ["sub", "exp", "iss", "aud"]},
        )
