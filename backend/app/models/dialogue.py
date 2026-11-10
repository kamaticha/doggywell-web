"""Dialogue session state (multi-turn conversation)."""
from datetime import datetime
from sqlalchemy import String, Integer, ForeignKey, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from ..db.session import Base


class DialogueSession(Base):
    """
    Keeps per-user conversational state. One session = one assessment attempt.
    `state` can be: AWAIT_DOG, AWAIT_PDPA, COLLECT_SYMPTOMS, ASK_QUESTION, DONE, ABORTED
    """
    __tablename__ = "dialogue_sessions"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    dog_id: Mapped[int | None] = mapped_column(
        ForeignKey("dogs.id", ondelete="CASCADE"), nullable=True
    )

    state: Mapped[str] = mapped_column(String(32), default="AWAIT_DOG")
    candidate_rules: Mapped[list] = mapped_column(JSON, default=list)   # rule codes being considered
    extracted_symptoms: Mapped[list] = mapped_column(JSON, default=list)
    answers: Mapped[dict] = mapped_column(JSON, default=dict)
    asked_questions: Mapped[list] = mapped_column(JSON, default=list)
    current_question_code: Mapped[str] = mapped_column(String(32), default="")

    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="sessions")
    assessment = relationship("Assessment", back_populates="session", uselist=False)
