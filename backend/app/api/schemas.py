"""Pydantic schemas (API request/response)."""
from __future__ import annotations
from datetime import date, datetime
from typing import Any
from pydantic import BaseModel, Field


# -------- Dog --------
class DogBase(BaseModel):
    name: str
    breed: str = ""
    sex: str = ""
    birth_date: date | None = None
    weight_kg: float | None = None
    is_brachycephalic: bool = False
    is_vaccinated: bool = False
    is_pregnant: bool = False
    has_chronic_disease: bool = False


class DogCreate(DogBase):
    pass


class DogUpdate(DogBase):
    pass


class DogOut(DogBase):
    id: int
    age_months: int | None = None
    created_at: datetime

    class Config:
        from_attributes = True


# -------- Assessment --------
class AssessmentStart(BaseModel):
    line_user_id: str
    dog_id: int
    text: str = Field(..., description="เจ้าของพิมพ์อธิบายอาการเริ่มต้น")


class AssessmentAnswer(BaseModel):
    session_id: int
    question_code: str
    value: Any


class AssessmentOut(BaseModel):
    id: int
    dog_id: int
    initial_text: str
    extracted_symptoms: list[str]
    answers: dict
    matched_rule_code: str
    suspected_disease: str
    triage_level: str
    recommendation: str
    created_at: datetime

    class Config:
        from_attributes = True


class StepOut(BaseModel):
    """What the frontend/LINE webhook should render next."""
    kind: str                                      # 'question' | 'result' | 'text'
    text: str = ""
    quick_reply: list[dict] | None = None
    data: dict | None = None
    session_id: int | None = None


# -------- Vet --------
class VetOut(BaseModel):
    id: int
    name: str
    address: str
    district: str
    province: str
    phone: str
    latitude: float | None
    longitude: float | None
    is_24h: bool
    accepts_emergency: bool

    class Config:
        from_attributes = True
