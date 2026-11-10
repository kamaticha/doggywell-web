from fastapi import APIRouter
from . import health, dogs, assessments, history, vets, webhook, liff_config, liff_open, debug

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(dogs.router, prefix="/api/dogs", tags=["dogs"])
api_router.include_router(assessments.router, prefix="/api/assessments", tags=["assessments"])
api_router.include_router(history.router, prefix="/api/history", tags=["history"])
api_router.include_router(vets.router, prefix="/api/vets", tags=["vets"])
api_router.include_router(webhook.router, prefix="/webhook", tags=["webhook"])
api_router.include_router(liff_config.router, prefix="/api/config", tags=["config"])
api_router.include_router(liff_open.router, tags=["liff-open"])
api_router.include_router(debug.router, prefix="/api/debug", tags=["debug"])
