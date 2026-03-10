import pytest
import pytest_asyncio

from app.core.exceptions import UnauthorizedError
from app.modules.auth.service import AuthService
from app.modules.user.repository import UserRepository
from app.modules.user.schema import UserCreate
from app.modules.user.service import UserService


@pytest_asyncio.fixture
async def user_service(db):
    return UserService(UserRepository(db))


@pytest_asyncio.fixture
async def auth_service(db):
    return AuthService(db)


@pytest_asyncio.fixture
async def existing_user(user_service):
    return await user_service.create(UserCreate(nome="Admin", username="admin", password="senha123"))


class TestAuthService:
    async def test_login_returns_tokens(self, auth_service, existing_user):
        access_token, refresh_token = await auth_service.login("admin", "senha123")
        assert access_token
        assert refresh_token

    async def test_login_wrong_password(self, auth_service, existing_user):
        with pytest.raises(UnauthorizedError):
            await auth_service.login("admin", "errada")

    async def test_login_unknown_user(self, auth_service):
        with pytest.raises(UnauthorizedError):
            await auth_service.login("naoexiste", "senha123")
