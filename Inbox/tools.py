"""What the AI can do with the user's inbox of suggested tasks.

There is deliberately no accept tool: only the user turns a suggestion into a task.
"""
from typing import Annotated, Any

from mcp.server import MCPServer
from mcp_types import ToolAnnotations
from pydantic import AwareDatetime, Field

from Core.Errors import APIError, ErrorModel, tool_errors
from Inbox.api import InboxAPI

SuggestionId = Annotated[int, Field(description="id of the suggestion, from list_inbox")]
Title = Annotated[str, Field(min_length=1, max_length=50, description="Short action, e.g. 'Draft the intro'. Make sure task is less then 60 minutes")]
Description = Annotated[str, Field(description="Why this task helps the goal. Describe what done looks like")]
Deadline = Annotated[AwareDatetime, Field(description="Due date and time with a timezone")]


def register(mcp: MCPServer, api: InboxAPI) -> None:
    @mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
    @tool_errors
    def list_inbox() -> Any:
        """List the suggestions waiting for the user. Check it before suggesting, to avoid repeats."""
        return {"suggestions": api.get_all()}

    @mcp.tool()
    @tool_errors
    def suggest_task(
        goal_id: Annotated[int, Field(description="id of the goal, from list_goals")],
        title: Title,
        description: Description,
        deadline: Deadline,
    ) -> Any:
        """Suggest a task for one of the user's goals.

        First check list_current_tasks, list_completed_tasks and list_inbox, so you don't repeat one.

        It goes to the user's inbox, where they accept or dismiss it.
        The inbox holds at most 10, so suggest only what matters.
        Make sure the task you are suggesting hasn't been done previously by checking the logs of the current goal.
        The tasks are meant to be so small that a user doesn't have to then break it down further in order to complete it. Never make tasks seem like another hastle.
        Each task must be one action, finishable in one sitting of 60 minutes or less. If the user asks for something bigger, even as "a task", split it and suggest each piece separately. Bad: "Create CI/CD pipeline with all tests". Good: "Run one inbox test in GitHub Actions".
        """
        return api.create(
            {"gid": goal_id, "title": title, "description": description, "deadline": deadline.isoformat()}
        )

    @mcp.tool()
    @tool_errors
    def update_suggestion(
        suggestion_id: SuggestionId,
        title: Title | None = None,
        description: Description | None = None,
        deadline: Deadline | None = None,
    ) -> Any:
        """Change a suggestion that is still in the inbox. Send only the fields to change."""
        changes = {
            "title": title,
            "description": description,
            "deadline": deadline.isoformat() if deadline else None,
        }
        changes = {key: value for key, value in changes.items() if value is not None}
        if not changes:
            raise APIError(ErrorModel(code="validation_error", message="Nothing to change"))
        return api.update({"id": suggestion_id, **changes})

    @mcp.tool(annotations=ToolAnnotations(destructive_hint=True))
    @tool_errors
    def dismiss_suggestion(suggestion_id: SuggestionId) -> Any:
        """Permanently remove a suggestion from the inbox, for example to make room."""
        api.delete(suggestion_id)
        return {"dismissed": suggestion_id}
