"""Backend endpoints for a goal's current and completed tasks."""
from datetime import datetime, timedelta, timezone
from typing import Any

from Core.APIClient import APIClient

EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


class TasksAPI:
    def __init__(self, client: APIClient) -> None:
        self._client = client

    def get_for_goal(self, goal_id: int) -> list[dict[str, Any]]:
        """Includes tasks completed or deleted in the last few minutes."""
        return self._client.get(f"tasks/get/forGoal/{goal_id}")

    def get_completed(self, goal_id: int) -> list[dict[str, Any]]:
        """Every completed task of a goal, newest first, from the completion logs."""
        # The weekly review endpoint takes any range, so ask it for all of time.
        review = self._client.get(
            "logs/review",
            params={
                "previous_start": (EPOCH - timedelta(days=1)).isoformat(),
                "start": EPOCH.isoformat(),
                "end": (datetime.now(timezone.utc) + timedelta(days=1)).isoformat(),
            },
        )
        return next((goal["tasks"] for goal in review["goals"] if goal["gid"] == goal_id), [])
