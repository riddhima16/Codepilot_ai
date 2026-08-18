from enum import Enum
from pydantic import BaseModel, Field
from uuid import UUID, uuid4


class TaskStatus(str, Enum):
    PENDING = "pending"
    PLANNING = "planning"
    AWAITING_PLAN_APPROVAL = "awaiting_plan_approval"
    CODING = "coding"
    AWAITING_CODE_APPROVAL = "awaiting_code_approval"
    REVIEWING = "reviewing"
    TESTING = "testing"
    COMPLETED = "completed"
    FAILED = "failed"


class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class Task(BaseModel):
    id: UUID = Field(default_factory=uuid4)

    repository: str
    issue_number: int
    description: str

    status: TaskStatus = TaskStatus.PENDING

    approval_status: ApprovalStatus = ApprovalStatus.PENDING
    approval_feedback: str | None = None

    plan: str | None = None
    code_changes: str | None = None
    review_result: str | None = None
    test_result: str | None = None
    documentation: str | None = None