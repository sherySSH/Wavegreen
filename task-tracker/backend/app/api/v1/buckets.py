from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db import models
from app.services import buckets
from app.schemas.buckets import Bucket
from app.db.session import get_db

router = APIRouter()


@router.get("", response_model=list[Bucket])
def read_buckets(
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
):
    return buckets.get_buckets(db)
