import uuid

from pydantic import BaseModel, ConfigDict, Field

class Token(BaseModel):
    access_token: str
    token_type: str

class UserBase(BaseModel):
    username: str = Field(min_length=3, max_length=50, pattern=r"^[A-Za-z0-9_.-]+$")

class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=72)


class LoginRequest(UserBase):
    password: str = Field(min_length=1, max_length=72)

class User(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
