"""Entry point: builds each layer once, plugs the features into the server and runs it."""
import httpx2
from mcp.server import MCPServer

import Goals.Routes.Routes as goals_routes
import Health.Routes.Routes as health_routes
from Core.Config import Config, load_config
from Core.Service.APIClient import APIClient
from Core.Service.Logging.Logger import get_logger
from Core.Service.Security.Auth.Auth import Auth
from Goals.Repo.Repo import GoalsRepo
from Goals.Service.Service import GoalsService
from Health.Repo.Repo import HealthRepo
from Health.Service.Service import HealthService


def create_server(config: Config) -> MCPServer:
    get_logger()
    mcp = MCPServer("Dacite", version="0.0.0", subscriptions=False)
    # A trailing slash, so paths like "goals/getall" join cleanly.
    http = httpx2.Client(base_url=config.base_url.rstrip("/") + "/", timeout=10)
    client = APIClient(http, Auth(http, config.refresh_token))

    health_routes.register(mcp, HealthService(HealthRepo(client)))
    goals_routes.register(mcp, GoalsService(GoalsRepo(client)))
    return mcp


if __name__ == "__main__":
    create_server(load_config()).run(transport="stdio")
