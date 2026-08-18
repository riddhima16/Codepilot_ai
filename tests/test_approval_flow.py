from codepilot_ai.models.task import ApprovalStatus, Task, TaskStatus
from codepilot_ai.orchestrator.workflow import WorkflowOrchestrator


def test_rejected_plan_does_not_start_coding():
    task = Task(
        repository="demo/repo",
        issue_number=43,
        description="Fix login validation bug",
        status=TaskStatus.AWAITING_PLAN_APPROVAL,
        approval_status=ApprovalStatus.REJECTED,
        approval_feedback="The plan needs more detail.",
        plan="Initial plan",
    )

    orchestrator = WorkflowOrchestrator()

    class FakeCoder:
        def run(self, task):
            raise AssertionError("Coder should not run after plan rejection")

    orchestrator.coder = FakeCoder()

    result = orchestrator.run(task)

    assert result.status == TaskStatus.AWAITING_PLAN_APPROVAL
    assert result.approval_status == ApprovalStatus.REJECTED
    assert result.approval_feedback == "The plan needs more detail."


def test_rejected_code_does_not_start_review():
    task = Task(
        repository="demo/repo",
        issue_number=43,
        description="Fix login validation bug",
        status=TaskStatus.AWAITING_CODE_APPROVAL,
        approval_status=ApprovalStatus.REJECTED,
        approval_feedback="The proposed changes need revision.",
        plan="Fix validation logic",
        code_changes="Updated login validation",
    )

    orchestrator = WorkflowOrchestrator()

    class FakeReviewer:
        def run(self, task):
            raise AssertionError("Reviewer should not run after code rejection")

    orchestrator.reviewer = FakeReviewer()

    result = orchestrator.run(task)

    assert result.status == TaskStatus.AWAITING_CODE_APPROVAL
    assert result.approval_status == ApprovalStatus.REJECTED
    assert result.approval_feedback == "The proposed changes need revision."
    