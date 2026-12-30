"""What the AI app can read about goals."""
from typing import Any

from mcp.server import MCPServer
from mcp_types import ToolAnnotations

from Core.Errors import resource_errors, tool_errors
from Goals.api import GoalsAPI


# What the AI needs to pick a goal; the rest would only fill its context window.
FIELDS = ("id", "title", "description", "deadline", "status")


def register(mcp: MCPServer, api: GoalsAPI) -> None:
    @mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
    @tool_errors
    def list_goals() -> Any:
        """List the user's goals. Call this first to get the goal_id that suggest_task needs."""
        return {"goals": [{key: goal.get(key) for key in FIELDS} for goal in api.get_all()]}

    @mcp.resource("users://all-goals")
    @resource_errors
    def get_goals() -> list[dict[str, Any]]:
        """The signed-in user's goals."""
        return api.get_all()
