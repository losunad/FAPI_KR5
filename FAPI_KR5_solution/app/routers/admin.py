from fastapi import APIRouter, Depends, HTTPException, Response, status
from app.dependencies import get_storage, require_admin
from app.schemas import User

router = APIRouter(prefix="/admin", tags=["admin"])

@router.get("/stats")
def get_stats(
    _: User = Depends(require_admin),
    storage: dict = Depends(get_storage),
):
    by_status = {"todo": 0, "in_progress": 0, "done": 0}
    for task in storage.values():
        by_status[task["status"]] = by_status.get(task["status"], 0) + 1
    return {"total_tasks": len(storage), "by_status": by_status}

@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def admin_delete_task(
    task_id: int,
    _: User = Depends(require_admin),
    storage: dict = Depends(get_storage),
):
    if task_id not in storage:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    storage.pop(task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
