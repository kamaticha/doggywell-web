"""
LIFF Opener — redirect endpoint for Rich Menu buttons.

Rich Menu URI action goes to /open/<page> on our backend → we return
HTTP 302 → Location: https://liff.line.me/<LIFF_ID> → LINE's in-app browser
follows redirect → the LIFF URL opens LIFF reliably.

This bypasses LINE's "system error" that happens when Rich Menu URI directly
points to a cross-channel LIFF URL.
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import RedirectResponse
from ..core.config import settings

router = APIRouter()


LIFF_IDS = {
    "profile":    lambda: settings.LIFF_ID_PROFILE,
    "assessment": lambda: settings.LIFF_ID_ASSESSMENT,
    "history":    lambda: settings.LIFF_ID_HISTORY,
    "kb":         lambda: settings.LIFF_ID_KB,
    "findvet":    lambda: settings.LIFF_ID_FINDVET,
}


@router.get("/open/{page}")
def open_liff(page: str):
    """Redirect to the LIFF URL for the given page."""
    fetcher = LIFF_IDS.get(page)
    if not fetcher:
        raise HTTPException(404, f"Unknown page: {page}")
    liff_id = fetcher()
    if not liff_id:
        raise HTTPException(500, f"LIFF ID not configured for: {page}")
    target = f"https://liff.line.me/{liff_id}"
    return RedirectResponse(url=target, status_code=302)
