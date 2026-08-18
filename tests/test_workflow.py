from codepilot_ai.models.task import ApprovalStatus, Task, TaskStatus
from codepilot_ai.orchestrator.workflow import WorkflowOrchestrator


def test_plan_approval_moves_task_to_coding():
    task = Task(
        repository="demo/repo",
        issue_number=43,
        description="Fix login validation bug",
        status=TaskStatus.AWAITING_PLAN_APPROVAL,
        approval_status=ApprovalStatus.APPROVED,
        plan="Fix validation logic",
    )

    orchestrator = WorkflowOrchestrator()

    class FakeCoder:
        def run(self, task):
            task.status = TaskStatus.AWAITING_CODE_APPROVAL
            task.code_changes = "Updated login validation"
            return task

    orchestrator.coder = FakeCoder()

    result = orchestrator.run(task)

    assert result.status == TaskStatus.AWAITING_CODE_APPROVAL
    assert result.code_changes == "Updated login validation"
    assert result.approval_status == ApprovalStatus.PENDING


def test_code_approval_moves_task_to_testing():
    task = Task(
        repository="demo/repo",
        issue_number=43,
        description="Fix login validation bug",
        status=TaskStatus.AWAITING_CODE_APPROVAL,
        approval_status=ApprovalStatus.APPROVED,
        plan="Fix validation logic",
        code_changes="Updated login validation",
    )

    orchestrator = WorkflowOrchestrator()

    class FakeReviewer:
        def run(self, task):
            task.status = TaskStatus.TESTING
            task.review_result = "Approved"
            return task

    orchestrator.reviewer = FakeReviewer()

    result = orchestrator.run(task)

    assert result.status == TaskStatus.TESTING
    assert result.review_result == "Approved"
    assert result.approval_status == ApprovalStatus.PENDING