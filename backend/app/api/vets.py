"""Vet directory (LIFF Find Vet page)."""
import math
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import select

from ..db import get_db
from ..models import VetHospital
from .schemas import VetOut

router = APIRouter()


def _haversine_km(lat1, lon1, lat2, lon2) -> float:
    R = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


@router.get("", response_model=list[VetOut])
def list_vets(
    db: Session = Depends(get_db),
    province: str | None = None,
    emergency_only: bool = False,
    lat: float | None = Query(None),
    lng: float | None = Query(None),
    limit: int = 20,
):
    q = select(VetHospital)
    if province:
        q = q.where(VetHospital.province == province)
    if emergency_only:
        q = q.where(VetHospital.accepts_emergency == True)  # noqa: E712
    rows = list(db.scalars(q))

    if lat is not None and lng is not None:
        rows = [r for r in rows if r.latitude and r.longitude]
        rows.sort(key=lambda r: _haversine_km(lat, lng, r.latitude, r.longitude))
    return rows[:limit]
