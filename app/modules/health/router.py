import logging

import redis as redis_lib
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db

router = APIRouter(prefix="/health", tags=["health"])
logger = logging.getLogger(__name__)


@router.get("")
def health_check(db: Session = Depends(get_db)):
    status = {"db": "ok", "redis": "ok"}
    http_status = 200

    try:
        db.execute(text("SELECT 1"))
    except Exception:
        logger.exception("Health check: DB unreachable")
        status["db"] = "unreachable"
        http_status = 503

    try:
        r = redis_lib.from_url(settings.REDIS_URL, socket_connect_timeout=1)
        r.ping()
    except Exception:
        logger.exception("Health check: Redis unreachable")
        status["redis"] = "unreachable"
        http_status = 503

    return JSONResponse(
        status_code=http_status,
        content={"status": "ok" if http_status == 200 else "degraded", **status},
    )
