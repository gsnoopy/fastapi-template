import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.user import User, UserRole
from app.modules.user.repository import UserRepository
from app.modules.user.schema import PaginatedUsers, UserCreate, UserResponse, UserUpdate
from app.modules.user.service import UserService
from app.security import get_current_user, require_roles

router = APIRouter(prefix="/users", tags=["users"])


def get_service(db: AsyncSession = Depends(get_db)) -> UserService:
    return UserService(UserRepository(db))


@router.get("/me", response_model=UserResponse)
async def get_me(
    current_user: User = Depends(get_current_user),
    service: UserService = Depends(get_service),
):
    return await service.get_by_id(current_user.id)


@router.get("", response_model=PaginatedUsers)
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    service: UserService = Depends(get_service),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    return await service.get_all(skip=skip, limit=limit)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: uuid.UUID,
    service: UserService = Depends(get_service),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    return await service.get_by_id(user_id)


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    data: UserCreate,
    service: UserService = Depends(get_service),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    return await service.create(data)


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: uuid.UUID,
    data: UserUpdate,
    service: UserService = Depends(get_service),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    return await service.update(user_id, data)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: uuid.UUID,
    service: UserService = Depends(get_service),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    await service.delete(user_id)
