import uuid
from datetime import datetime

from pydantic import BaseModel, Field

from app.models.user import UserRole

_USERNAME_PATTERN = r"^[a-z0-9_]+$"


class UserCreate(BaseModel):
    nome: str = Field(..., min_length=2, max_length=100)
    username: str = Field(..., min_length=3, max_length=50, pattern=_USERNAME_PATTERN)
    password: str = Field(..., min_length=6)
    role: UserRole = UserRole.USER


class UserUpdate(BaseModel):
    nome: str | None = Field(None, min_length=2, max_length=100)
    username: str | None = Field(None, min_length=3, max_length=50, pattern=_USERNAME_PATTERN)


class UserResponse(BaseModel):
    id: uuid.UUID
    nome: str
    username: str
    role: UserRole
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PaginatedUsers(BaseModel):
    items: list[UserResponse]
    total: int
    skip: int
    limit: int
