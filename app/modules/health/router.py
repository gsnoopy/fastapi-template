import logging

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.security.refresh import _get_redis

router = APIRouter(prefix="/health", tags=["health"])
logger = logging.getLogger(__name__)


@router.get("")
async def health_check(db: AsyncSession = Depends(get_db)):
    status = {"db": "ok", "redis": "ok"}
    http_status = 200

    try:
        await db.execute(text("SELECT 1"))
    except Exception:
        logger.exception("Health check: DB unreachable")
        status["db"] = "unreachable"
        http_status = 503

    try:
        await _get_redis().ping()
    except Exception:
        logger.exception("Health check: Redis unreachable")
        status["redis"] = "unreachable"
        http_status = 503

    return JSONResponse(
        status_code=http_status,
        content={"status": "ok" if http_status == 200 else "degraded", **status},
    )
