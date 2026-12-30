"""What the AI app can read about goals."""
from typing import Any

from mcp.server import MCPServer

from Core.Errors import resource_errors
from Goals.api import GoalsAPI


def register(mcp: MCPServer, api: GoalsAPI) -> None:
    @mcp.resource("users://all-goals")
    @resource_errors
    def get_goals() -> list[dict[str, Any]]:
        """The signed-in user's goals."""
        return api.get_all()
