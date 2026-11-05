"""
Dialogue Manager
================
Orchestrates the multi-turn assessment flow.

States
------
    AWAIT_PDPA        — ask user to accept PDPA
    AWAIT_DOG         — ask which dog this is about
    COLLECT_SYMPTOMS  — initial free-text message
    ASK_QUESTION      — iteratively ask clarifying questions
    DONE              — produce final assessment
    ABORTED           — user cancelled

Each turn returns a DialogueStep telling the webhook what to render
(a Quick Reply, a plain prompt, or the final Flex result).
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any

from sqlalchemy.orm import Session
from sqlalchemy import select

from ..models import Dog, Question, VTLRule, DialogueSession, Assessment
from ..nlp import extract_symptoms, extract_context_answers
from ..rules import RuleEngine, EvaluationContext


# -------- step DTOs (what the webhook builds a LINE message from) --------
@dataclass
class DialogueStep:
    kind: str                 # 'question' | 'select_dog' | 'pdpa' | 'result' | 'text'
    text: str = ""
    quick_reply: list[dict] | None = None  # [{label, value}]
    data: dict | None = None  # e.g. assessment summary


# -------- helpers --------
def _rule_rows_to_dicts(rules: list[VTLRule]) -> list[dict]:
    return [
        dict(
            code=r.code,
            disease=r.disease,
            triage_level=r.triage_level,
            priority=r.priority,
            conditions=r.conditions,
            questions=r.questions,
            recommendation_th=r.recommendation_th,
        )
        for r in rules
    ]


def _dog_facts(dog: Dog | None) -> dict[str, Any]:
    if not dog:
        return {}
    return {
        "is_brachycephalic": dog.is_brachycephalic,
        "is_vaccinated": dog.is_vaccinated,
        "is_pregnant": dog.is_pregnant,
        "age_months": dog.age_months,
    }


class DialogueManager:
    """One instance per request; stateless outside of DB."""

    def __init__(self, db: Session):
        self.db = db

    # ---------- public API ----------
    def start(self, user_id: int, dog_id: int | None, initial_text: str) -> tuple[DialogueSession, DialogueStep]:
        """Create a new session + process the opening user message."""
        symptoms = extract_symptoms(initial_text)
        # Pre-fill answers that the owner already stated in the opening text
        # (e.g., "2 ชั่วโมง", "ลูกหมา 2 เดือน", "ไม่ได้ฉีดวัคซีน")
        prefilled = extract_context_answers(initial_text)

        session = DialogueSession(
            user_id=user_id,
            dog_id=dog_id,
            state="ASK_QUESTION" if symptoms else "COLLECT_SYMPTOMS",
            extracted_symptoms=symptoms,
            answers=prefilled,
            candidate_rules=[],
            asked_questions=list(prefilled.keys()),
        )
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)

        step = self._advance(session, initial_text=initial_text)
        return session, step

    def handle_answer(self, session: DialogueSession, question_code: str, value: Any) -> DialogueStep:
        """Record an answer and advance the state machine."""
        answers = dict(session.answers)
        answers[question_code] = value
        session.answers = answers

        asked = list(session.asked_questions)
        if question_code not in asked:
            asked.append(question_code)
        session.asked_questions = asked
        self.db.commit()

        return self._advance(session)

    def handle_followup_text(self, session: DialogueSession, text: str) -> DialogueStep:
        """Additional free-text input — merge new symptoms AND pre-filled answers."""
        new_syms = extract_symptoms(text)
        merged = list({*session.extracted_symptoms, *new_syms})
        session.extracted_symptoms = merged

        # Also extract context answers from this text (duration, age, etc.)
        new_answers = extract_context_answers(text)
        if new_answers:
            answers = dict(session.answers)
            answers.update({k: v for k, v in new_answers.items() if k not in answers})
            session.answers = answers
            asked = list(session.asked_questions)
            for k in new_answers:
                if k not in asked:
                    asked.append(k)
            session.asked_questions = asked

        self.db.commit()
        return self._advance(session, initial_text=text)

    # ---------- core state machine ----------
    def _advance(self, session: DialogueSession, initial_text: str = "") -> DialogueStep:
        dog = self.db.get(Dog, session.dog_id) if session.dog_id else None

        if not session.extracted_symptoms and session.state == "COLLECT_SYMPTOMS":
            return DialogueStep(
                kind="text",
                text=("ขออธิบายอาการของน้องหมาเพิ่มเติมหน่อยนะคะ 🐕\n"
                      "เช่น 'อาเจียน 3 ครั้ง ท้องเสีย ซึม' หรือพิมพ์ \"เริ่มใหม่\" เพื่อยกเลิก"),
            )

        ctx = EvaluationContext(
            symptoms=set(session.extracted_symptoms),
            answers=dict(session.answers),
            dog_facts=_dog_facts(dog),
        )

        rules = self.db.scalars(select(VTLRule)).all()
        engine = RuleEngine(_rule_rows_to_dicts(rules))
        match, candidates = engine.evaluate(ctx)

        if match:
            # finalize
            assessment = Assessment(
                user_id=session.user_id,
                dog_id=session.dog_id,
                session_id=session.id,
                initial_text=initial_text,
                extracted_symptoms=session.extracted_symptoms,
                answers=session.answers,
                matched_rule_code=match.rule_code,
                suspected_disease=match.disease,
                triage_level=match.triage_level,
                recommendation=match.recommendation_th,
            )
            self.db.add(assessment)
            session.state = "DONE"
            self.db.commit()
            self.db.refresh(assessment)
            return DialogueStep(
                kind="result",
                text=f"ผลประเมิน: {match.triage_level}",
                data={
                    "assessment_id": assessment.id,
                    "triage_level": match.triage_level,
                    "disease": match.disease,
                    "rule_code": match.rule_code,
                    "recommendation": match.recommendation_th,
                    "symptoms": session.extracted_symptoms,
                },
            )

        if not candidates:
            # Nothing matches, nothing to ask → GREEN default
            session.state = "DONE"
            self.db.commit()
            return DialogueStep(
                kind="result",
                text="อาการที่แจ้งไม่เข้ากับโรคที่ระบบประเมินได้ชัดเจน",
                data={
                    "triage_level": "GREEN",
                    "disease": "Unknown",
                    "rule_code": "",
                    "recommendation": ("ยังไม่พบสัญญาณเร่งด่วน แต่หากอาการยังไม่ดีขึ้น "
                                       "ภายใน 24 ชม. แนะนำปรึกษาสัตวแพทย์"),
                    "symptoms": session.extracted_symptoms,
                },
            )

        # Ask the next most informative question
        next_q_code = engine.next_question(candidates)
        # Guard against re-asking
        asked = set(session.asked_questions)
        while next_q_code and next_q_code in asked:
            # drop that candidate list's reliance by removing it from each
            for c in candidates:
                if next_q_code in c.missing_questions:
                    c.missing_questions.remove(next_q_code)
            next_q_code = engine.next_question(candidates)

        if not next_q_code:
            # Can't disambiguate further → pick highest-severity candidate
            best = min(candidates, key=lambda c: {"RED": 0, "ORANGE": 1, "YELLOW": 2, "GREEN": 3}[c.triage_level])
            session.state = "DONE"
            self.db.commit()
            return DialogueStep(
                kind="result",
                text=f"ผลประเมินเบื้องต้น (ข้อมูลไม่ครบ): {best.triage_level}",
                data={
                    "triage_level": best.triage_level,
                    "disease": best.disease,
                    "rule_code": best.rule_code,
                    "recommendation": best.recommendation_th + "\n(หมายเหตุ: ประเมินจากข้อมูลที่มี)",
                    "symptoms": session.extracted_symptoms,
                },
            )

        q = self.db.scalar(select(Question).where(Question.code == next_q_code))
        if not q:
            session.state = "DONE"
            self.db.commit()
            return DialogueStep(kind="text", text="⚠️ ขออภัย ระบบมีปัญหาภายใน กรุณาเริ่มใหม่")

        session.current_question_code = q.code
        session.state = "ASK_QUESTION"
        self.db.commit()

        if q.answer_type == "yes_no":
            choices = [{"label": "ใช่", "value": "yes"}, {"label": "ไม่", "value": "no"}]
        else:
            choices = q.choices

        return DialogueStep(
            kind="question",
            text=q.text_th,
            quick_reply=[{"label": c["label"], "value": c["value"], "question_code": q.code} for c in choices],
        )
