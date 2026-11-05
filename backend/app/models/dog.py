"""Dog (owner's pet) — supports multi-dog per user."""
from datetime import datetime, date
from sqlalchemy import String, Integer, Float, ForeignKey, Date, DateTime, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from ..db.session import Base


class Dog(Base):
    __tablename__ = "dogs"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)

    name: Mapped[str] = mapped_column(String(64))
    breed: Mapped[str] = mapped_column(String(64), default="")
    sex: Mapped[str] = mapped_column(String(10), default="")       # M / F / unknown
    birth_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    weight_kg: Mapped[float | None] = mapped_column(Float, nullable=True)

    is_brachycephalic: Mapped[bool] = mapped_column(Boolean, default=False)  # ปั๊ก, บูลด็อก
    is_vaccinated: Mapped[bool] = mapped_column(Boolean, default=False)
    is_pregnant: Mapped[bool] = mapped_column(Boolean, default=False)
    has_chronic_disease: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    owner = relationship("User", back_populates="dogs")
    assessments = relationship("Assessment", back_populates="dog", cascade="all, delete-orphan")

    @property
    def age_months(self) -> int | None:
        if not self.birth_date:
            return None
        today = date.today()
        return (today.year - self.birth_date.year) * 12 + (today.month - self.birth_date.month)
