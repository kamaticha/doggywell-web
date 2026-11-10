"""Assessment result (final triage output)."""
from datetime import datetime
from sqlalchemy import String, Integer, ForeignKey, DateTime, JSON, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from ..db.session import Base


class Assessment(Base):
    __tablename__ = "assessments"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    dog_id: Mapped[int] = mapped_column(
        ForeignKey("dogs.id", ondelete="CASCADE"), index=True
    )
    session_id: Mapped[int | None] = mapped_column(
        ForeignKey("dialogue_sessions.id", ondelete="SET NULL"), nullable=True
    )

    initial_text: Mapped[str] = mapped_column(Text)                 # ข้อความแรกจากเจ้าของ
    extracted_symptoms: Mapped[list] = mapped_column(JSON, default=list)
    answers: Mapped[dict] = mapped_column(JSON, default=dict)       # {q_code: value}
    matched_rule_code: Mapped[str] = mapped_column(String(32), default="")
    suspected_disease: Mapped[str] = mapped_column(String(64), default="")
    triage_level: Mapped[str] = mapped_column(String(10))            # RED/ORANGE/YELLOW/GREEN
    recommendation: Mapped[str] = mapped_column(Text, default="")

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)

    user = relationship("User", back_populates="assessments")
    dog = relationship("Dog", back_populates="assessments")
    session = relationship("DialogueSession", back_populates="assessment")
