import pytest_asyncio

from app.models.user import UserRole
from app.modules.user.repository import UserRepository
from app.modules.user.schema import UserCreate
from app.modules.user.service import UserService
from app.security import get_current_user
from main import app


@pytest_asyncio.fixture
async def admin_user(db):
    service = UserService(UserRepository(db))
    return await service.create(UserCreate(nome="Admin", username="admin", password="senha123", role=UserRole.ADMIN))


@pytest_asyncio.fixture
async def regular_user(db):
    service = UserService(UserRepository(db))
    return await service.create(UserCreate(nome="User", username="user", password="senha123"))


@pytest_asyncio.fixture
async def client_as_admin(client, admin_user):
    app.dependency_overrides[get_current_user] = lambda: admin_user
    yield client
    app.dependency_overrides.pop(get_current_user, None)


@pytest_asyncio.fixture
async def client_as_user(client, regular_user):
    app.dependency_overrides[get_current_user] = lambda: regular_user
    yield client
    app.dependency_overrides.pop(get_current_user, None)


class TestUserRouter:
    def test_create_user_as_admin(self, client_as_admin):
        res = client_as_admin.post("/v1/users", json={
            "nome": "Novo", "username": "novo", "password": "senha123"
        })
        assert res.status_code == 201
        assert res.json()["username"] == "novo"

    def test_create_user_as_regular_user_forbidden(self, client_as_user):
        res = client_as_user.post("/v1/users", json={
            "nome": "Novo", "username": "novo", "password": "senha123"
        })
        assert res.status_code == 403

    def test_list_users_as_admin(self, client_as_admin, admin_user):
        res = client_as_admin.get("/v1/users")
        assert res.status_code == 200
        assert "items" in res.json()

    def test_get_me(self, client_as_user):
        res = client_as_user.get("/v1/users/me")
        assert res.status_code == 200
        assert res.json()["username"] == "user"

    def test_delete_user_as_admin(self, client_as_admin, regular_user):
        res = client_as_admin.delete(f"/v1/users/{regular_user.id}")
        assert res.status_code == 204
