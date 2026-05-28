from fastapi import APIRouter, Depends, HTTPException, Response, status
from app.dependencies import get_current_user, get_storage
from app.schemas import TaskCreate, TaskOut, TaskStatusUpdate, User
from app.storage import next_task_id

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(
    task: TaskCreate,
    current_user: User = Depends(get_current_user),
    storage: dict = Depends(get_storage),
):
    task_id = next_task_id()
    item = {"id": task_id, **task.model_dump(), "owner_id": current_user.id}
    storage[task_id] = item
    return item

@router.get("", response_model=list[TaskOut])
def list_tasks(
    status: str | None = None,
    min_priority: int | None = None,
    current_user: User = Depends(get_current_user),
    storage: dict = Depends(get_storage),
):
    tasks = [t for t in storage.values() if t["owner_id"] == current_user.id]
    if status is not None:
        tasks = [t for t in tasks if t["status"] == status]
    if min_priority is not None:
        tasks = [t for t in tasks if t["priority"] >= min_priority]
    return tasks

@router.get("/{task_id}", response_model=TaskOut)
def get_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    storage: dict = Depends(get_storage),
):
    task = storage.get(task_id)
    if task is None or task["owner_id"] != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task

@router.patch("/{task_id}/status", response_model=TaskOut)
def update_task_status(
    task_id: int,
    payload: TaskStatusUpdate,
    current_user: User = Depends(get_current_user),
    storage: dict = Depends(get_storage),
):
    task = storage.get(task_id)
    if task is None or task["owner_id"] != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    task["status"] = payload.status
    return task

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    storage: dict = Depends(get_storage),
):
    task = storage.get(task_id)
    if task is None or task["owner_id"] != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    storage.pop(task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
