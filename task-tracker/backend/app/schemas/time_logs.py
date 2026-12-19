import uuid
from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

class TimeLogCreate(BaseModel):
    hours: int = Field(..., ge=-24, le=24)
    work_date: Optional[date] = None
    note: Optional[str] = Field(None, max_length=500)

    @field_validator("hours")
    @classmethod
    def hours_must_be_nonzero(cls, value: int) -> int:
        if value == 0:
            raise ValueError("hours must not be zero")
        return value

    @field_validator("work_date")
    @classmethod
    def work_date_not_in_future(cls, value: Optional[date]) -> Optional[date]:
        # Allow one day of slack so users ahead of UTC can log "today".
        if value is not None and (value - date.today()).days > 1:
            raise ValueError("work_date cannot be in the future")
        return value

    @field_validator("note")
    @classmethod
    def blank_note_is_none(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        return value.strip() or None

class TimeLog(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    task_id: uuid.UUID
    user_id: uuid.UUID
    hours: int
    work_date: date
    note: Optional[str]
    logged_at: datetime
