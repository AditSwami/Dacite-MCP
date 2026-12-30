"""What the AI app can read about goals."""
from typing import Any

from mcp.server import MCPServer

from Goals.Service.Service import GoalsService


def register(mcp: MCPServer, service: GoalsService) -> None:
    @mcp.resource("users://all-goals")
    def get_goals() -> list[dict[str, Any]]:
        """The signed-in user's goals."""
        return service.get_goals()
