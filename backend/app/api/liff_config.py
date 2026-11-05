"""Expose LIFF IDs to the frontend (so IDs aren't hardcoded in JS)."""
from fastapi import APIRouter
from ..core.config import settings

router = APIRouter()


@router.get("/liff")
def get_liff_config():
    return {
        "profile": settings.LIFF_ID_PROFILE,
        "assessment": settings.LIFF_ID_ASSESSMENT,
        "history": settings.LIFF_ID_HISTORY,
        "kb": settings.LIFF_ID_KB,
        "findvet": settings.LIFF_ID_FINDVET,
        "base_url": settings.BASE_URL,
        "google_maps_key": settings.GOOGLE_MAPS_API_KEY,
    }
