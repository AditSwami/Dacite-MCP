"""What the AI can read about a goal's tasks. It can't create, change or complete them."""
from typing import Annotated, Any

from mcp.server import MCPServer
from mcp_types import ToolAnnotations
from pydantic import Field

from Core.Errors import tool_errors
from Tasks.api import TasksAPI

GoalId = Annotated[int, Field(description="id of the goal, from list_goals")]
# Only what the AI needs, so results don't fill its context window.
FIELDS = ("title", "description", "deadline")
READ_ONLY = ToolAnnotations(read_only_hint=True)


def register(mcp: MCPServer, api: TasksAPI) -> None:
    @mcp.tool(annotations=READ_ONLY)
    @tool_errors
    def list_current_tasks(goal_id: GoalId) -> Any:
        """List a goal's unfinished tasks. Check it before suggesting a task, to avoid repeats."""
        tasks = api.get_for_goal(goal_id)  # a 404 here means the goal doesn't exist
        return {
            "tasks": [
                {key: task.get(key) for key in FIELDS}
                for task in tasks
                if task.get("removed_at") is None and not task.get("status")
            ]
        }

    @mcp.tool(annotations=READ_ONLY)
    @tool_errors
    def list_completed_tasks(
        goal_id: GoalId,
        limit: Annotated[int, Field(ge=1, le=100, description="How many of the newest to return")] = 20,
    ) -> Any:
        """List what the user already finished for a goal, newest first.

        Use it to suggest the next step instead of work that is already done.
        """
        api.get_for_goal(goal_id)  # the logs answer an unknown goal with nothing, so check it
        completed = api.get_completed(goal_id)
        return {
            "total": len(completed),
            "tasks": [
                {"title": task.get("title"), "completed_at": task.get("completion_time")}
                for task in completed[:limit]
            ],
        }
