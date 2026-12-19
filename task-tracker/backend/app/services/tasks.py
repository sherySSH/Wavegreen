import uuid

from sqlalchemy.orm import Session

from app.db import models
from app.schemas.tasks import TaskCreate, TaskUpdate

def get_task(db: Session, task_id: uuid.UUID, user_id: uuid.UUID):
    return (
        db.query(models.Task)
        .filter(models.Task.id == task_id, models.Task.user_id == user_id)
        .first()
    )


def get_tasks(
    db: Session,
    user_id: uuid.UUID,
    bucket_id: uuid.UUID | None = None,
    status: models.TaskStatus | None = None,
):
    query = db.query(models.Task).filter(models.Task.user_id == user_id)
    if bucket_id is not None:
        query = query.filter(models.Task.bucket_id == bucket_id)
    if status is not None:
        query = query.filter(models.Task.status == status)
    return query.order_by(models.Task.created_at.desc()).all()

def create_task(db: Session, task_in: TaskCreate, user_id: uuid.UUID):
    task = models.Task(**task_in.model_dump(), user_id=user_id)
    db.add(task)
    if task.hours_spent:
        db.add(models.TimeLog(task=task, user_id=user_id, hours=task.hours_spent))
    db.commit()
    db.refresh(task)
    return task

def update_task(
    db: Session, task_id: uuid.UUID, user_id: uuid.UUID, task_in: TaskUpdate
):
    task = get_task(db, task_id, user_id)
    if task:
        update_data = task_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(task, field, value)
        db.commit()
        db.refresh(task)
    return task

def delete_task(db: Session, task_id: uuid.UUID, user_id: uuid.UUID):
    task = get_task(db, task_id, user_id)
    if task:
        db.delete(task)
        db.commit()
    return task
