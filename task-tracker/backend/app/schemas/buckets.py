import uuid

from pydantic import BaseModel, ConfigDict, Field

class BucketBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    display_order: int = Field(default=0, ge=0)

class Bucket(BucketBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
