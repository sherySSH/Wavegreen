import uuid
from datetime import date

from sqlalchemy.orm import Session

from app.db import models
from app.schemas.time_logs import TimeLogCreate


def _lock_task(db: Session, task_id: uuid.UUID, user_id: uuid.UUID):
    return (
        db.query(models.Task)
        .filter(models.Task.id == task_id, models.Task.user_id == user_id)
        .with_for_update()
        .first()
    )


def add_time(
    db: Session, task_id: uuid.UUID, user_id: uuid.UUID, time_log_in: TimeLogCreate
):
    task = _lock_task(db, task_id, user_id)
    if task is None:
        return None
    new_total = task.hours_spent + time_log_in.hours
    if new_total < 0:
        db.rollback()
        raise ValueError("Time Taken cannot be negative")

    time_log = models.TimeLog(
        task_id=task_id,
        user_id=user_id,
        hours=time_log_in.hours,
        work_date=time_log_in.work_date or date.today(),
        note=time_log_in.note,
    )
    task.hours_spent = new_total
    db.add(time_log)
    db.commit()
    db.refresh(time_log)
    db.refresh(task)
    return task, time_log


def delete_time_log(
    db: Session, task_id: uuid.UUID, log_id: uuid.UUID, user_id: uuid.UUID
):
    """Remove a log entry and reverse its hours on the task.

    Returns the updated task, or None if the task or entry does not exist.
    """
    task = _lock_task(db, task_id, user_id)
    if task is None:
        return None
    time_log = (
        db.query(models.TimeLog)
        .filter(models.TimeLog.id == log_id, models.TimeLog.task_id == task_id)
        .first()
    )
    if time_log is None:
        db.rollback()
        return None
    new_total = task.hours_spent - time_log.hours
    if new_total < 0:
        db.rollback()
        raise ValueError("Removing this entry would make Time Taken negative")

    task.hours_spent = new_total
    db.delete(time_log)
    db.commit()
    db.refresh(task)
    return task


def get_time_logs_by_task(db: Session, task_id: uuid.UUID, user_id: uuid.UUID):
    return (
        db.query(models.TimeLog)
        .join(models.Task)
        .filter(models.TimeLog.task_id == task_id, models.Task.user_id == user_id)
        .order_by(models.TimeLog.work_date.desc(), models.TimeLog.logged_at.desc())
        .all()
    )
