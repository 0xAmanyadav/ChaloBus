from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.core.database import get_db
from app.core.redis_client import redis_client

router = APIRouter()

@router.get("/health", tags=["Health Check"])
async def health_check(db: Session = Depends(get_db)):
    db_status = "Healthy"
    redis_status = "Healthy"

    # 1. Real Database connection check (PostgreSQL)
    try:
        db.execute(text("SELECT 1"))
    except Exception as e:
        db_status = f"Unhealthy: {str(e)}"

    # 2. Real Redis connection check
    try:
        if redis_client:
            redis_client.ping()
        else:
            redis_status = "Disconnected / Not Running"
    except Exception as e:
        redis_status = f"Unhealthy: {str(e)}"

    return {
        "status": "success" if db_status == "Healthy" and "Unhealthy" not in redis_status else "degraded",
        "project": "ChaloBus",
        "backend": "FastAPI (Python)",
        "database": db_status,
        "redis": redis_status
    }