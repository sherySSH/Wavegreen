import uuid

from sqlalchemy.orm import Session

from app.db import models


def get_bucket(db: Session, bucket_id: uuid.UUID):
    return db.query(models.Bucket).filter(models.Bucket.id == bucket_id).first()


def get_buckets(db: Session):
    return db.query(models.Bucket).order_by(models.Bucket.display_order).all()
