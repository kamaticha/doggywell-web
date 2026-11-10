"""Debug endpoint — for troubleshooting history issues."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select, desc

from ..db import get_db
from ..models import User, Dog, Assessment, DialogueSession

router = APIRouter()


@router.get("/whoami")
def whoami(line_user_id: str, db: Session = Depends(get_db)):
    """Diagnostic: show the state for a given LINE user id.
    Usage: /api/debug/whoami?line_user_id=Uf63f02d31ee16f71145b33675fd239f5
    """
    user = db.scalar(select(User).where(User.line_user_id == line_user_id))
    if not user:
        return {"found": False, "line_user_id": line_user_id}

    dogs = db.scalars(select(Dog).where(Dog.user_id == user.id).order_by(Dog.created_at)).all()
    sessions = db.scalars(
        select(DialogueSession).where(DialogueSession.user_id == user.id).order_by(desc(DialogueSession.updated_at)).limit(5)
    ).all()
    assessments = db.scalars(
        select(Assessment).where(Assessment.user_id == user.id).order_by(desc(Assessment.created_at)).limit(10)
    ).all()

    return {
        "found": True,
        "user": {"id": user.id, "line_user_id": user.line_user_id},
        "dogs": [{"id": d.id, "name": d.name, "created_at": str(d.created_at)} for d in dogs],
        "recent_sessions": [
            {"id": s.id, "dog_id": s.dog_id, "state": s.state,
             "symptoms": s.extracted_symptoms, "updated_at": str(s.updated_at)}
            for s in sessions
        ],
        "assessments": [
            {"id": a.id, "dog_id": a.dog_id, "triage": a.triage_level,
             "disease": a.suspected_disease, "rule": a.matched_rule_code,
             "symptoms": a.extracted_symptoms, "created_at": str(a.created_at)}
            for a in assessments
        ],
    }
