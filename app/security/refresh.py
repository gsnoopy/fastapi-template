import secrets
import uuid

import redis.asyncio as aioredis

from app.core.config import settings

_client: aioredis.Redis | None = None


def _get_redis() -> aioredis.Redis:
    global _client
    if _client is None:
        _client = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
    return _client


async def create_refresh_token(user_id: uuid.UUID) -> str:
    token = secrets.token_urlsafe(32)
    ttl = settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400
    await _get_redis().setex(f"refresh:{token}", ttl, str(user_id))
    return token


async def verify_refresh_token(token: str) -> uuid.UUID | None:
    value = await _get_redis().get(f"refresh:{token}")
    if value is None:
        return None
    return uuid.UUID(value)


async def revoke_refresh_token(token: str) -> None:
    await _get_redis().delete(f"refresh:{token}")
