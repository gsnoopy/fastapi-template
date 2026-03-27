import asyncio

import bcrypt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import UnauthorizedError
from app.models.user import User
from app.security.jwt import create_access_token
from app.security.refresh import (
    _get_redis,
    create_refresh_token,
    revoke_refresh_token,
    verify_refresh_token,
)

_LOCKOUT_PREFIX = "lockout:"
_FAILED_PREFIX = "failed:"

# Hash dummy usado quando o username não existe — garante tempo constante de resposta
# e impede que atacantes enumerem usuários válidos medindo latência do login
_DUMMY_HASH = bcrypt.hashpw(b"dummy-constant-time", bcrypt.gensalt()).decode()


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def _check_lockout(self, username: str) -> None:
        r = _get_redis()
        if await r.exists(f"{_LOCKOUT_PREFIX}{username}"):
            raise UnauthorizedError("Conta bloqueada temporariamente. Tente novamente mais tarde.")

    async def _record_failed_attempt(self, username: str) -> None:
        r = _get_redis()
        key = f"{_FAILED_PREFIX}{username}"
        attempts = await r.incr(key)
        if attempts == 1:
            await r.expire(key, settings.LOGIN_LOCKOUT_SECONDS)
        if attempts >= settings.LOGIN_MAX_ATTEMPTS:
            await r.setex(f"{_LOCKOUT_PREFIX}{username}", settings.LOGIN_LOCKOUT_SECONDS, "1")
            await r.delete(key)

    async def _clear_failed_attempts(self, username: str) -> None:
        await _get_redis().delete(f"{_FAILED_PREFIX}{username}")

    async def login(self, username: str, password: str) -> tuple[str, str]:
        await self._check_lockout(username)
        result = await self.db.execute(select(User).where(User.username == username))
        user = result.scalar_one_or_none()
        hash_to_check = user.password if user else _DUMMY_HASH
        password_ok = await asyncio.to_thread(
            lambda: bcrypt.checkpw(password.encode(), hash_to_check.encode())
        )
        if not user or not password_ok:
            await self._record_failed_attempt(username)
            raise UnauthorizedError("Username ou senha inválidos")
        if not user.is_active:
            raise UnauthorizedError("Conta desativada")
        await self._clear_failed_attempts(username)
        return create_access_token(user.id, user.role, user.is_active), await create_refresh_token(user.id)

    async def refresh(self, refresh_token: str) -> tuple[str, str]:
        user_id = await verify_refresh_token(refresh_token)
        if user_id is None:
            raise UnauthorizedError("Refresh token inválido ou expirado")
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user or not user.is_active:
            raise UnauthorizedError("Refresh token inválido ou expirado")
        await revoke_refresh_token(refresh_token)
        return create_access_token(user.id, user.role, user.is_active), await create_refresh_token(user.id)

    async def logout(self, refresh_token: str) -> None:
        await revoke_refresh_token(refresh_token)
