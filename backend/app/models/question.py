"""Question bank — standardized questions used in the dialogue flow."""
from sqlalchemy import String, JSON, Text
from sqlalchemy.orm import Mapped, mapped_column
from ..db.session import Base


class Question(Base):
    """
    code      : canonical key (e.g. "Q_BLOOD_IN_STOOL")
    text_th   : Thai text displayed to user
    answer_type: 'yes_no' | 'choice' | 'number' | 'free_text'
    choices   : list of {label, value} for choice type
    related_rules: rule codes this question discriminates
    """
    __tablename__ = "questions"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    text_th: Mapped[str] = mapped_column(Text)
    answer_type: Mapped[str] = mapped_column(String(16), default="yes_no")
    choices: Mapped[list] = mapped_column(JSON, default=list)
    related_rules: Mapped[list] = mapped_column(JSON, default=list)
    priority: Mapped[int] = mapped_column(default=5)   # lower = asked first
