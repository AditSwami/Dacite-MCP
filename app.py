"""Entry point: builds each layer once, plugs the features into the server and runs it."""
import sys

import httpx2
from mcp.server import MCPServer

import Goals.tools as goals_tools
import Health.tools as health_tools
import Inbox.tools as inbox_tools
import Tasks.tools as tasks_tools
from Core.APIClient import APIClient
from Core.Auth import Auth
from Core.Config import Config, load_config
from Core.Logger import get_logger
from Goals.api import GoalsAPI
from Inbox.api import InboxAPI
from Tasks.api import TasksAPI


def create_server(config: Config) -> MCPServer:
    get_logger()
    mcp = MCPServer("Dacite", version="0.0.0", subscriptions=False)
    # A trailing slash, so paths like "goals/getall" join cleanly.
    http = httpx2.Client(base_url=config.base_url.rstrip("/") + "/", timeout=10)
    client = APIClient(http, Auth(http, config.refresh_token))

    health_tools.register(mcp, client)
    goals_tools.register(mcp, GoalsAPI(client))
    inbox_tools.register(mcp, InboxAPI(client))
    tasks_tools.register(mcp, TasksAPI(client))
    return mcp


if __name__ == "__main__":
    server = create_server(load_config())
    if "--http" in sys.argv:
        # No login of its own: it listens on this computer only. Don't expose it.
        server.run(transport="streamable-http", host="127.0.0.1", port=8001)
    else:
        server.run(transport="stdio")
