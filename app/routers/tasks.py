from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response

from app.dependencies import get_current_user, get_storage
from app.schemas import Task, TaskCreate, TaskStatus, TaskStatusUpdate, User
from app.storage import TaskStorage


router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=Task, status_code=201)
def create_task(
    task_data: TaskCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
) -> Task:
    return storage.create(task_data, current_user.id)


@router.get("", response_model=list[Task])
def get_tasks(
    current_user: Annotated[User, Depends(get_current_user)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
    status: TaskStatus | None = None,
    min_priority: int | None = None,
) -> list[Task]:
    tasks = [task for task in storage.all() if task.owner_id == current_user.id]
    if status is not None:
        tasks = [task for task in tasks if task.status == status]
    if min_priority is not None:
        tasks = [task for task in tasks if task.priority >= min_priority]
    return tasks


@router.get("/{task_id}", response_model=Task)
def get_task(
    task_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
) -> Task:
    task = storage.get(task_id)
    if task is None or task.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.patch("/{task_id}/status", response_model=Task)
def update_task_status(
    task_id: int,
    update_data: TaskStatusUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
) -> Task:
    task = storage.get(task_id)
    if task is None or task.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Task not found")

    updated_task = task.model_copy(update={"status": update_data.status})
    storage.tasks[task_id] = updated_task
    return updated_task


@router.delete("/{task_id}", status_code=204)
def delete_task(
    task_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
) -> Response:
    task = storage.get(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Cannot delete another user's task")

    storage.delete(task_id)
    return Response(status_code=204)
