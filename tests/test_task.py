from codepilot_ai.models.task import Task, TaskStatus, ApprovalStatus


def test_task_defaults():
    task = Task(
        repository="demo/repo",
        issue_number=43,
        description="Fix login validation bug",
    )

    assert task.repository == "demo/repo"
    assert task.issue_number == 43
    assert task.description == "Fix login validation bug"
    assert task.status == TaskStatus.PENDING
    assert task.approval_status == ApprovalStatus.PENDING 