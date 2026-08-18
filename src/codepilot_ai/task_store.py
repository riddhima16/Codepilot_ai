from uuid import UUID

from codepilot_ai.models.task import Task


class TaskStore:
    def __init__(self):
        self._tasks: dict[UUID, Task] = {}

    def save(self, task: Task) -> Task:
        self._tasks[task.id] = task
        return task

    def get(self, task_id: UUID) -> Task | None:
        return self._tasks.get(task_id)