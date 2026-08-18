from codepilot_ai.agents.coder import CoderAgent
from codepilot_ai.agents.documentation import DocumentationAgent
from codepilot_ai.agents.planner import PlannerAgent
from codepilot_ai.agents.reviewer import ReviewerAgent
from codepilot_ai.agents.tester import TesterAgent
from codepilot_ai.models.task import ApprovalStatus, Task, TaskStatus


class WorkflowOrchestrator:

    def __init__(self):
        self.planner = PlannerAgent()
        self.coder = CoderAgent()
        self.reviewer = ReviewerAgent()
        self.tester = TesterAgent()
        self.documentation = DocumentationAgent()

    def run(self, task: Task) -> Task:

        # Step 1: Create implementation plan
        if task.status == TaskStatus.PENDING:
            task = self.planner.run(task)

        # Step 2: Run coder after plan approval
        elif (
            task.status == TaskStatus.AWAITING_PLAN_APPROVAL
            and task.approval_status == ApprovalStatus.APPROVED
        ):
            task.approval_status = ApprovalStatus.PENDING
            task.approval_feedback = None

            task = self.coder.run(task)

        # Step 3: Run reviewer after code approval
        elif (
            task.status == TaskStatus.AWAITING_CODE_APPROVAL
            and task.approval_status == ApprovalStatus.APPROVED
        ):
            task.approval_status = ApprovalStatus.PENDING
            task.approval_feedback = None

            task = self.reviewer.run(task)

        # Step 4: Run testing
        elif task.status == TaskStatus.TESTING:
            task = self.tester.run(task)

            # Tester marks successful testing as COMPLETED.
            # Generate final documentation after that.
            if task.status == TaskStatus.COMPLETED:
                task = self.documentation.run(task)

        return task