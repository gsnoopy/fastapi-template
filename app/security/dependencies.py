import uuid

import jwt
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer

from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.models.user import User, UserRole
from app.security.jwt import decode_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/v1/auth/login")


async def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    try:
        payload = decode_token(token)
        user = User(
            id=uuid.UUID(payload["sub"]),
            role=UserRole(payload["role"]),
            is_active=payload["is_active"],
        )
    except (jwt.PyJWTError, KeyError, ValueError):
        raise UnauthorizedError("Token inválido ou expirado")

    if not user.is_active:
        raise UnauthorizedError("Token inválido ou expirado")
    return user


def require_roles(*roles: UserRole):
    async def dependency(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in roles:
            raise ForbiddenError("Permissão insuficiente")
        return current_user
    return dependency
