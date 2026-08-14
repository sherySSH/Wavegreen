import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, field_validator

class TimeLogCreate(BaseModel):
    hours: int

    @field_validator("hours")
    @classmethod
    def hours_must_be_nonzero(cls, value: int) -> int:
        if value == 0:
            raise ValueError("hours must not be zero")
        return value

class TimeLog(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    task_id: uuid.UUID
    hours: int
    logged_at: datetime
