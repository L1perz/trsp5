from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response

from app.dependencies import get_storage, require_admin
from app.schemas import User
from app.storage import TaskStorage


router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats")
def get_stats(
    _admin: Annotated[User, Depends(require_admin)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
):
    by_status = {"todo": 0, "in_progress": 0, "done": 0}
    for task in storage.all():
        by_status[task.status] += 1
    return {"total_tasks": len(storage.tasks), "by_status": by_status}


@router.delete("/tasks/{task_id}", status_code=204)
def delete_any_task(
    task_id: int,
    _admin: Annotated[User, Depends(require_admin)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
) -> Response:
    if not storage.delete(task_id):
        raise HTTPException(status_code=404, detail="Task not found")
    return Response(status_code=204)
