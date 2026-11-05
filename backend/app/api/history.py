"""Assessment history (LIFF History page)."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select, desc

from ..db import get_db
from ..models import Assessment, User
from .deps import current_user_from_header
from .schemas import AssessmentOut

router = APIRouter()


@router.get("", response_model=list[AssessmentOut])
def list_history(
    user: User = Depends(current_user_from_header),
    db: Session = Depends(get_db),
    limit: int = 50,
    dog_id: int | None = None,
):
    q = select(Assessment).where(Assessment.user_id == user.id)
    if dog_id:
        q = q.where(Assessment.dog_id == dog_id)
    q = q.order_by(desc(Assessment.created_at)).limit(limit)
    return db.scalars(q).all()


@router.get("/{assessment_id}", response_model=AssessmentOut)
def get_assessment(assessment_id: int, user: User = Depends(current_user_from_header), db: Session = Depends(get_db)):
    a = db.get(Assessment, assessment_id)
    if not a or a.user_id != user.id:
        from fastapi import HTTPException
        raise HTTPException(404)
    return a
