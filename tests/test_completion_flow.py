from codepilot_ai.models.task import Task, TaskStatus
from codepilot_ai.orchestrator.workflow import WorkflowOrchestrator


def test_testing_completes_workflow_and_generates_documentation():
    task = Task(
        repository="demo/repo",
        issue_number=43,
        description="Fix login validation bug",
        status=TaskStatus.TESTING,
        plan="Fix validation logic",
        code_changes="Updated login validation",
        review_result="Approved",
    )

    orchestrator = WorkflowOrchestrator()

    class FakeTester:
        def run(self, task):
            task.test_result = "PASS"
            task.status = TaskStatus.COMPLETED
            return task

    orchestrator.tester = FakeTester()

    result = orchestrator.run(task)

    assert result.status == TaskStatus.COMPLETED
    assert result.test_result == "PASS"
    assert result.documentation is not None
    assert "Implementation Documentation" in result.documentation