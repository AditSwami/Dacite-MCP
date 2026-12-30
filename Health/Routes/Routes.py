"""What the AI can call about the backend's health."""
from typing import Any

from mcp.server import MCPServer

from Health.Service.Service import HealthService


def register(mcp: MCPServer, service: HealthService) -> None:
    @mcp.tool()
    def check_health() -> Any:
        """Check that the Dacite backend is running."""
        return service.check()
