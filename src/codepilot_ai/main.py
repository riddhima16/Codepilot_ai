from uuid import UUID

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from codepilot_ai.api.approvals import (
    router as approval_router,
    set_task_store,
)
from codepilot_ai.models.task import Task, TaskStatus
from codepilot_ai.task_store import TaskStore
from codepilot_ai.orchestrator.workflow import WorkflowOrchestrator


app = FastAPI(
    title="CodePilot AI",
    description="AI Software Engineering Assistant",
    version="1.0.0",
)

task_store = TaskStore()
set_task_store(task_store)

app.include_router(approval_router)


class TaskCreateRequest(BaseModel):
    repository: str
    issue_number: int
    description: str


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/tasks")
def create_task(request: TaskCreateRequest):
    task = Task(
        repository=request.repository,
        issue_number=request.issue_number,
        description=request.description,
    )

    task_store.save(task)

    return task


@app.get("/tasks/{task_id}")
def get_task(task_id: str):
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

    return task


@app.post("/tasks/{task_id}/run")
def run_task(task_id: str):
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

    orchestrator = WorkflowOrchestrator()

    try:
        task = orchestrator.run(task)

    except Exception as e:
        # Reset the task if an external AI/API call fails.
        task.status = TaskStatus.PENDING
        task_store.save(task)

        raise HTTPException(
            status_code=503,
            detail=f"Agent execution failed: {str(e)}",
        )

    task_store.save(task)

    return task