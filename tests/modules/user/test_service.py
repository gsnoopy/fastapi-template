import uuid

import pytest
import pytest_asyncio

from app.core.exceptions import ConflictError, NotFoundError
from app.modules.user.repository import UserRepository
from app.modules.user.schema import UserCreate, UserUpdate
from app.modules.user.service import UserService


@pytest_asyncio.fixture
async def service(db):
    return UserService(UserRepository(db))


@pytest_asyncio.fixture
async def created_user(service):
    data = UserCreate(nome="João Silva", username="joao", password="senha123")
    return await service.create(data)


class TestUserService:
    async def test_create_user(self, service):
        data = UserCreate(nome="João Silva", username="joao", password="senha123")
        user = await service.create(data)
        assert user.id is not None
        assert user.username == "joao"

    async def test_create_duplicate_username_raises_conflict(self, service, created_user):
        data = UserCreate(nome="Outro", username="joao", password="senha123")
        with pytest.raises(ConflictError):
            await service.create(data)

    async def test_get_by_id(self, service, created_user):
        user = await service.get_by_id(created_user.id)
        assert user.username == "joao"

    async def test_get_by_id_not_found(self, service):
        with pytest.raises(NotFoundError):
            await service.get_by_id(uuid.uuid4())

    async def test_get_all_pagination(self, service):
        for i in range(5):
            await service.create(UserCreate(nome=f"User {i}", username=f"user{i}", password="senha123"))
        result = await service.get_all(skip=0, limit=3)
        assert result.total == 5
        assert len(result.items) == 3

    async def test_update_user(self, service, created_user):
        updated = await service.update(created_user.id, UserUpdate(nome="João Atualizado"))
        assert updated.nome == "João Atualizado"

    async def test_update_username_conflict(self, service, created_user):
        other = await service.create(UserCreate(nome="Outro", username="outro", password="senha123"))
        with pytest.raises(ConflictError):
            await service.update(other.id, UserUpdate(username="joao"))

    async def test_delete_user(self, service, created_user):
        await service.delete(created_user.id)
        with pytest.raises(NotFoundError):
            await service.get_by_id(created_user.id)
