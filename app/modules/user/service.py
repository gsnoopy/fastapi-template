import asyncio
import uuid

import bcrypt

from app.core.exceptions import ConflictError, NotFoundError
from app.modules.user.repository import UserRepository
from app.modules.user.schema import PaginatedUsers, UserCreate, UserResponse, UserUpdate


class UserService:
    def __init__(self, repository: UserRepository):
        self.repository = repository

    async def get_all(self, skip: int = 0, limit: int = 20) -> PaginatedUsers:
        users, total = await self.repository.get_all(skip=skip, limit=limit)
        return PaginatedUsers(items=users, total=total, skip=skip, limit=limit)

    async def get_by_id(self, user_id: uuid.UUID) -> UserResponse:
        user = await self.repository.get_by_id(user_id)
        if not user:
            raise NotFoundError("Usuário não encontrado")
        return UserResponse.model_validate(user)

    async def create(self, data: UserCreate) -> UserResponse:
        if await self.repository.get_by_username(data.username):
            raise ConflictError("Username já em uso")
        hashed = await asyncio.to_thread(
            lambda: bcrypt.hashpw(data.password.encode(), bcrypt.gensalt()).decode()
        )
        user = await self.repository.create(data, hashed)
        return UserResponse.model_validate(user)

    async def update(self, user_id: uuid.UUID, data: UserUpdate) -> UserResponse:
        user = await self.repository.get_by_id(user_id)
        if not user:
            raise NotFoundError("Usuário não encontrado")
        if data.username and data.username != user.username:
            if await self.repository.get_by_username(data.username):
                raise ConflictError("Username já em uso")
        updated = await self.repository.update(user, data)
        return UserResponse.model_validate(updated)

    async def delete(self, user_id: uuid.UUID) -> None:
        user = await self.repository.get_by_id(user_id)
        if not user:
            raise NotFoundError("Usuário não encontrado")
        await self.repository.delete(user)
