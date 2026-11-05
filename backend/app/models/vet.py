"""Veterinary hospital directory."""
from sqlalchemy import String, Float, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from ..db.session import Base


class VetHospital(Base):
    __tablename__ = "vet_hospitals"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(128), index=True)
    address: Mapped[str] = mapped_column(Text, default="")
    district: Mapped[str] = mapped_column(String(64), default="")
    province: Mapped[str] = mapped_column(String(64), default="", index=True)
    phone: Mapped[str] = mapped_column(String(32), default="")
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    is_24h: Mapped[bool] = mapped_column(Boolean, default=False)
    accepts_emergency: Mapped[bool] = mapped_column(Boolean, default=True)
    google_place_id: Mapped[str] = mapped_column(String(128), default="")
