"""Thai symptom term dictionary (NLP mapping)."""
from sqlalchemy import String, JSON
from sqlalchemy.orm import Mapped, mapped_column
from ..db.session import Base


class SymptomTerm(Base):
    """
    canonical : canonical English/key symptom id (e.g. 'bloody_vomit')
    thai_terms: list of Thai surface forms ['อาเจียนเลือด', 'อ้วกเลือด', 'แหวะเลือด']
    severity_weight: 1..3 (3 = alarming)
    """
    __tablename__ = "symptom_terms"

    id: Mapped[int] = mapped_column(primary_key=True)
    canonical: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    thai_terms: Mapped[list] = mapped_column(JSON, default=list)
    category: Mapped[str] = mapped_column(String(32), default="")   # gi / respiratory / neuro / tick / ...
    severity_weight: Mapped[int] = mapped_column(default=1)
