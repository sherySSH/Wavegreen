import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.db.models import TaskStatus

class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    status: TaskStatus = TaskStatus.BACKLOG
    hours_spent: int = Field(0, ge=0)

class TaskCreate(TaskBase):
    bucket_id: uuid.UUID

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    status: Optional[TaskStatus] = None
    bucket_id: Optional[uuid.UUID] = None

class Task(TaskBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    bucket_id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
