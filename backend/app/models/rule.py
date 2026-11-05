"""VTL rule (clinical rule for triage decision)."""
from sqlalchemy import String, Integer, JSON, Text
from sqlalchemy.orm import Mapped, mapped_column
from ..db.session import Base


class VTLRule(Base):
    """
    code         : "R-PARVO-1"
    disease      : "Parvovirus" | "HeatStroke" | "TickBorne" | "CRITICAL"
    triage_level : "RED" | "ORANGE" | "YELLOW" | "GREEN"
    conditions   : list of condition dicts. Each: {type, key, op, value}
                   e.g. {"type":"symptom","key":"bloody_vomit"}
                        {"type":"answer","key":"Q_AGE_MONTHS","op":"lt","value":6}
                        {"type":"context","key":"is_vaccinated","op":"eq","value":false}
    questions    : list of question codes to confirm this rule
    recommendation_th : Thai advice shown to user
    """
    __tablename__ = "vtl_rules"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    disease: Mapped[str] = mapped_column(String(32), index=True)
    triage_level: Mapped[str] = mapped_column(String(10), index=True)
    priority: Mapped[int] = mapped_column(default=5)  # lower = checked first
    conditions: Mapped[list] = mapped_column(JSON, default=list)
    questions: Mapped[list] = mapped_column(JSON, default=list)
    recommendation_th: Mapped[str] = mapped_column(Text, default="")
    reference_citation: Mapped[str] = mapped_column(String(256), default="")
