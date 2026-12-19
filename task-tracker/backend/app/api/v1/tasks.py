from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import uuid

from app.services import tasks as task_service
from app.services import time_logs as time_log_service
from app.schemas.tasks import Task, TaskCreate, TaskUpdate
from app.schemas.time_logs import TimeLog, TimeLogCreate
from app.db.session import get_db
from app.core.security import get_current_user
from app.db import models

router = APIRouter()


@router.get("", response_model=list[Task])
def read_tasks(
    bucket_id: uuid.UUID | None = None,
    task_status: models.TaskStatus | None = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return task_service.get_tasks(
        db, current_user.id, bucket_id=bucket_id, status=task_status
    )


@router.post("", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(
    task_in: TaskCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    bucket = db.get(models.Bucket, task_in.bucket_id)
    if bucket is None:
        raise HTTPException(status_code=404, detail="Bucket not found")
    return task_service.create_task(db, task_in=task_in, user_id=current_user.id)


@router.get("/{task_id}", response_model=Task)
def read_task(
    task_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    task = task_service.get_task(db, task_id=task_id, user_id=current_user.id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.patch("/{task_id}", response_model=Task)
def update_task(
    task_id: uuid.UUID,
    task_in: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    task = task_service.get_task(db, task_id=task_id, user_id=current_user.id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task_in.bucket_id is not None and db.get(models.Bucket, task_in.bucket_id) is None:
        raise HTTPException(status_code=404, detail="Bucket not found")
    return task_service.update_task(
        db, task_id=task_id, user_id=current_user.id, task_in=task_in
    )


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    task = task_service.delete_task(db, task_id=task_id, user_id=current_user.id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return None


@router.post("/{task_id}/time-logs", response_model=Task)
def create_time_log(
    task_id: uuid.UUID,
    time_log_in: TimeLogCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    try:
        result = time_log_service.add_time(
            db, task_id, current_user.id, time_log_in
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if result is None:
        raise HTTPException(status_code=404, detail="Task not found")
    task, _ = result
    return task


@router.get("/{task_id}/time-logs", response_model=list[TimeLog])
def read_time_logs(
    task_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    if task_service.get_task(db, task_id, current_user.id) is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return time_log_service.get_time_logs_by_task(db, task_id, current_user.id)


@router.delete("/{task_id}/time-logs/{log_id}", response_model=Task)
def delete_time_log(
    task_id: uuid.UUID,
    log_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    try:
        task = time_log_service.delete_time_log(db, task_id, log_id, current_user.id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if task is None:
        raise HTTPException(status_code=404, detail="Time log not found")
    return task
