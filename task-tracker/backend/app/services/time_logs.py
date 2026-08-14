import uuid

from sqlalchemy.orm import Session

from app.db import models
from app.schemas.time_logs import TimeLogCreate


def add_time(
    db: Session, task_id: uuid.UUID, user_id: uuid.UUID, time_log_in: TimeLogCreate
):
    task = (
        db.query(models.Task)
        .filter(models.Task.id == task_id, models.Task.user_id == user_id)
        .with_for_update()
        .first()
    )
    if task is None:
        return None
    new_total = task.hours_spent + time_log_in.hours
    if new_total < 0:
        raise ValueError("Time Taken cannot be negative")

    time_log = models.TimeLog(task_id=task_id, hours=time_log_in.hours)
    task.hours_spent = new_total
    db.add(time_log)
    db.commit()
    db.refresh(time_log)
    db.refresh(task)
    return task, time_log


def get_time_logs_by_task(db: Session, task_id: uuid.UUID, user_id: uuid.UUID):
    return (
        db.query(models.TimeLog)
        .join(models.Task)
        .filter(models.TimeLog.task_id == task_id, models.Task.user_id == user_id)
        .order_by(models.TimeLog.logged_at.desc())
        .all()
    )
