"""What the AI can call about the backend's health."""
from typing import Any

from mcp.server import MCPServer

from Core.APIClient import APIClient
from Core.Errors import tool_errors


def register(mcp: MCPServer, client: APIClient) -> None:
    @mcp.tool()
    @tool_errors
    def check_health() -> Any:
        """Check that the Dacite backend is running."""
        return client.get("", private=False)
