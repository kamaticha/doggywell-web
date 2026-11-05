"""User (LINE user)."""
from datetime import datetime
from sqlalchemy import String, Boolean, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from ..db.session import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    line_user_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    display_name: Mapped[str] = mapped_column(String(128), default="")
    pdpa_accepted: Mapped[bool] = mapped_column(Boolean, default=False)
    pdpa_accepted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    dogs = relationship("Dog", back_populates="owner", cascade="all, delete-orphan")
    assessments = relationship("Assessment", back_populates="user")
    sessions = relationship("DialogueSession", back_populates="user")
