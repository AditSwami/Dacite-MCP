"""Health check logic."""
from typing import Any

from Health.Repo.Repo import HealthRepo


class HealthService:
    def __init__(self, repo: HealthRepo) -> None:
        self._repo = repo

    def check(self) -> Any:
        return self._repo.check()
