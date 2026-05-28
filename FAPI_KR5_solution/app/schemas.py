from typing import Literal, Optional
from pydantic import BaseModel, Field

TaskStatus = Literal["todo", "in_progress", "done"]

class User(BaseModel):
    id: int
    role: str = "user"

class TaskCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=80)
    description: Optional[str] = None
    status: TaskStatus = "todo"
    priority: int = Field(..., ge=1, le=5)

class TaskOut(TaskCreate):
    id: int
    owner_id: int

class TaskStatusUpdate(BaseModel):
    status: TaskStatus

class RoomUsers(BaseModel):
    room_id: str
    users: list[str]
