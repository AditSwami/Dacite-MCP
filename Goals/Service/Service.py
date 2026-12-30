"""Goal logic."""
from typing import Any

from Goals.Repo.Repo import GoalsRepo


class GoalsService:
    def __init__(self, repo: GoalsRepo) -> None:
        self._repo = repo

    def get_goals(self) -> list[dict[str, Any]]:
        return self._repo.get_all()
