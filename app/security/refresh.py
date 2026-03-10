import secrets

import redis

from app.core.config import settings

_client: redis.Redis | None = None


def _get_redis() -> redis.Redis:
    global _client
    if _client is None:
        _client = redis.from_url(settings.REDIS_URL, decode_responses=True)
    return _client


def create_refresh_token(user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    ttl = settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400
    _get_redis().setex(f"refresh:{token}", ttl, str(user_id))
    return token


def verify_refresh_token(token: str) -> int | None:
    value = _get_redis().get(f"refresh:{token}")
    if value is None:
        return None
    return int(value)


def revoke_refresh_token(token: str) -> None:
    _get_redis().delete(f"refresh:{token}")
