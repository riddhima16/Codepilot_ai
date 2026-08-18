from uuid import UUID

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from codepilot_ai.models.task import ApprovalStatus, TaskStatus
from codepilot_ai.orchestrator.workflow import WorkflowOrchestrator


class ApprovalRequest(BaseModel):
    approved: bool
    feedback: str | None = None


router = APIRouter(prefix="/approvals", tags=["Approvals"])

task_store = None
orchestrator = WorkflowOrchestrator()


def set_task_store(store):
    global task_store
    task_store = store


@router.post("/{task_id}")
def approve_task(task_id: str, request: ApprovalRequest):
    try:
        task_uuid = UUID(task_id)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid task ID",
        )

    task = task_store.get(task_uuid)

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    # Approval is only allowed at an approval gate.
    if task.status not in (
        TaskStatus.AWAITING_PLAN_APPROVAL,
        TaskStatus.AWAITING_CODE_APPROVAL,
    ):
        raise HTTPException(
            status_code=400,
            detail=(
                "Task is not waiting for approval. "
                f"Current status: {task.status}"
            ),
        )

    if request.approved:
        task.approval_status = ApprovalStatus.APPROVED
    else:
        task.approval_status = ApprovalStatus.REJECTED

    task.approval_feedback = request.feedback

    task_store.save(task)

    # Only approved tasks continue automatically.
    if request.approved:
        try:
            task = orchestrator.run(task)
        except Exception as e:
            task.status = TaskStatus.PENDING
            task_store.save(task)

            raise HTTPException(
                status_code=503,
                detail=f"Agent execution failed: {str(e)}",
            )

        task_store.save(task)

    return task


@router.post("/continue/{task_id}")
def continue_task(task_id: str):
    try:
        task_uuid = UUID(task_id)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid task ID",
        )

    task = task_store.get(task_uuid)

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    if task.status != TaskStatus.TESTING:
        raise HTTPException(
            status_code=400,
            detail=(
                "Task is not ready for testing. "
                f"Current status: {task.status}"
            ),
        )

    try:
        task = orchestrator.run(task)
    except Exception as e:
        task.status = TaskStatus.PENDING
        task_store.save(task)

        raise HTTPException(
            status_code=503,
            detail=f"Agent execution failed: {str(e)}",
        )

    task_store.save(task)

    return task