from codepilot_ai.models.task import Task
from codepilot_ai.task_store import TaskStore


def test_task_store_save_and_get():
    store = TaskStore()

    task = Task(
        repository="demo/repo",
        issue_number=43,
        description="Fix login validation bug",
    )

    store.save(task)

    retrieved_task = store.get(task.id)

    assert retrieved_task is task
    assert retrieved_task.id == task.id