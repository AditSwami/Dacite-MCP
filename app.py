"""Entry point: builds each layer once, plugs the features into the server and runs it."""
import sys

import httpx2
from mcp.server import MCPServer
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.settings import AuthSettings

import Goals.tools as goals_tools
import Health.tools as health_tools
import Inbox.tools as inbox_tools
import Tasks.tools as tasks_tools
from Core.APIClient import APIClient
from Core.Auth import Auth
from Core.Config import Config, load_config
from Core.Logger import get_logger
from Core.Verifier import WorkOSVerifier
from Goals.api import GoalsAPI
from Inbox.api import InboxAPI
from Tasks.api import TasksAPI


def create_server(config: Config, *, http: bool = False) -> MCPServer:
    get_logger()
    login = {}
    user_id = lambda: config.user_id
    if http:
        # Over HTTP each request brings its own user. Never fall back to DACITE_UID.
        if not config.authkit_url:
            raise SystemExit("AUTHKIT_DOMAIN is not set, so HTTP requests can't be checked.")
        login = {
            "token_verifier": WorkOSVerifier(config.authkit_url, config.mcp_url),
            "auth": AuthSettings(issuer_url=config.authkit_url, resource_server_url=config.mcp_url), # type: ignore
        }
        user_id = _signed_in_user
    mcp = MCPServer("Dacite", version="0.0.0", subscriptions=False, **login)
    # A trailing slash, so paths like "goals/getall" join cleanly.
    backend = httpx2.Client(base_url=config.base_url.rstrip("/") + "/", timeout=10)
    client = APIClient(backend, Auth(config.private_key_file, user_id))

    health_tools.register(mcp, client)
    goals_tools.register(mcp, GoalsAPI(client))
    inbox_tools.register(mcp, InboxAPI(client))
    tasks_tools.register(mcp, TasksAPI(client))
    return mcp


def _signed_in_user() -> str | None:
    """The user in the checked token of the request being handled."""
    token = get_access_token()
    return token.subject if token else None


if __name__ == "__main__":
    http = "--http" in sys.argv
    config = load_config()
    server = create_server(config, http=http)
    if http:
        # Local only unless MCP_HOST says otherwise. Stateless, so no request inherits another's user.
        server.run(transport="streamable-http", host=config.host, port=8001, stateless_http=True)
    else:
        server.run(transport="stdio")
