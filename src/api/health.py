# src/api/health.py
from fastapi import APIRouter
from src.core.app import logger

router = APIRouter()

@router.get("/health")
async def health_check():
    logger.debug("Health check requested")
    return {"status": "ok", "service": "cloudkit-api"}