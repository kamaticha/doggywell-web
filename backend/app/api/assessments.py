"""Assessment flow endpoints (LIFF Assessment page + webhook share these)."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Dog, DialogueSession, User
from ..services import DialogueManager
from .deps import current_user_from_header
from .schemas import AssessmentStart, AssessmentAnswer, StepOut

router = APIRouter()


def _step_to_out(step, session_id: int | None = None) -> StepOut:
    return StepOut(
        kind=step.kind,
        text=step.text,
        quick_reply=step.quick_reply,
        data=step.data,
        session_id=session_id,
    )


@router.post("/start", response_model=StepOut)
def start_assessment(
    payload: AssessmentStart,
    user: User = Depends(current_user_from_header),
    db: Session = Depends(get_db),
):
    dog = db.get(Dog, payload.dog_id)
    if not dog or dog.user_id != user.id:
        raise HTTPException(404, "Dog not found")
    mgr = DialogueManager(db)
    session, step = mgr.start(user.id, dog.id, payload.text)
    return _step_to_out(step, session_id=session.id)


@router.post("/answer", response_model=StepOut)
def answer_question(
    payload: AssessmentAnswer,
    user: User = Depends(current_user_from_header),
    db: Session = Depends(get_db),
):
    session = db.get(DialogueSession, payload.session_id)
    if not session or session.user_id != user.id:
        raise HTTPException(404, "Session not found")
    mgr = DialogueManager(db)
    step = mgr.handle_answer(session, payload.question_code, payload.value)
    return _step_to_out(step, session_id=session.id)
