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

    _EXAMPLE_PROMPT = (
        "พิมพ์บอก DOGGY ได้เลย เช่น\n"
        "- หมาอาเจียน 3 ครั้ง ซึม ไม่กินข้าว\n"
        "- หอบหนัก ตัวร้อน อยู่กลางแดด 1 ชั่วโมง\n"
        "- เห็บเยอะ เหงือกซีด เลือดกำเดาไหล\n\n"
        "DOGGY จะประเมินให้อัตโนมัติ 🐾"
    )

    def start_with_dog_selection(self, user_id: int) -> tuple[DialogueSession | None, DialogueStep]:
        """Rich Menu 'ประเมินอาการ' tapped. Handles 3 cases:
          - No dogs → ask for the dog's name in chat
          - One dog → pick it, prompt for symptoms
          - Many dogs → Quick Reply to pick"""
        dogs = self.db.scalars(
            select(Dog).where(Dog.user_id == user_id).order_by(Dog.created_at)
        ).all()

        # No dogs yet → register the first one via chat
        if not dogs:
            session = DialogueSession(
                user_id=user_id, dog_id=None,
                state="WAITING_DOG_NAME", extracted_symptoms=[],
                answers={}, candidate_rules=[], asked_questions=[],
            )
            self.db.add(session)
            self.db.commit()
            self.db.refresh(session)
            return session, DialogueStep(
                kind="text",
                text=("ยินดีต้อนรับสู่ DOGGYWELL 🐕\n\n"
                      "น้องหมาของคุณชื่ออะไร?\n"
                      "พิมพ์ชื่อตอบมาได้เลย 🐾"),
            )

        # 1 or more dogs → always show selector (+ option to add new dog)
        session = DialogueSession(
            user_id=user_id, dog_id=None,
            state="SELECT_DOG", extracted_symptoms=[],
            answers={}, candidate_rules=[], asked_questions=[],
        )
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)

        if len(dogs) == 1:
            prompt = (f"ประเมินให้ {dogs[0].name} เหมือนเดิม "
                      f"หรือต้องการเพิ่มน้องหมาตัวใหม่? 🐕")
        else:
            prompt = "ประเมินให้น้องตัวไหนดี? 🐕"

        quick_reply = [
            {"label": d.name[:20], "value": d.id, "question_code": "SELECT_DOG"}
            for d in dogs
        ]
        # Add "new dog" option at the end
        quick_reply.append(
            {"label": "+ เพิ่มน้องใหม่", "value": "__NEW__", "question_code": "SELECT_DOG"}
        )

        return session, DialogueStep(
            kind="question",
            text=prompt,
            quick_reply=quick_reply,
        )

    def handle_dog_name(self, session: DialogueSession, name: str) -> DialogueStep:
        """User typed a dog name in WAITING_DOG_NAME state → create dog record."""
        name = name.strip()[:64]
        if not name or len(name) < 1:
            return DialogueStep(
                kind="text",
                text="พิมพ์ชื่อน้องหมามาหน่อยได้ไหม เช่น ลูกตาล, Parker 🐾"
            )
        dog = Dog(user_id=session.user_id, name=name)
        self.db.add(dog)
        self.db.commit()
        self.db.refresh(dog)
        session.dog_id = dog.id
        session.state = "COLLECT_SYMPTOMS"
        self.db.commit()
        return DialogueStep(
            kind="text",
            text=(f"สวัสดี {dog.name}! บันทึกเรียบร้อย 🐕\n\n"
                  f"{self._EXAMPLE_PROMPT}"),
        )

    def handle_dog_selection(self, session: DialogueSession, dog_id) -> DialogueStep:
        """Called when user picks a dog in SELECT_DOG state.
        dog_id can be an int (existing dog) or the string '__NEW__' (add a new dog)."""
        # New dog path
        if dog_id == "__NEW__" or dog_id == -1:
            session.dog_id = None
            session.state = "WAITING_DOG_NAME"
            self.db.commit()
            return DialogueStep(
                kind="text",
                text=("รบกวนพิมพ์ชื่อของน้องหมาตัวใหม่ 🐾\n"
                      "ระบบจะบันทึกให้อัตโนมัติ แล้วเริ่มประเมินต่อได้เลย"),
            )
        # Existing dog path
        try:
            dog_id = int(dog_id)
        except (ValueError, TypeError):
            return DialogueStep(kind="text", text="ไม่เจอน้องตัวนี้ในระบบเลย 🐾")
        dog = self.db.get(Dog, dog_id)
        if not dog or dog.user_id != session.user_id:
            return DialogueStep(kind="text", text="ไม่เจอน้องตัวนี้ในระบบเลย 🐾")
        session.dog_id = dog_id
        session.state = "COLLECT_SYMPTOMS"
        self.db.commit()
        return DialogueStep(
            kind="text",
            text=f"เริ่มประเมินให้ {dog.name} เลยนะ 🐕\n\n{self._EXAMPLE_PROMPT}",
        )

    def handle_answer(self, session: DialogueSession, question_code: str, value: Any) -> DialogueStep:
        """Record an answer and advance the state machine."""
        # Special: SELECT_DOG is for picking which dog to assess (or adding a new one)
        if question_code == "SELECT_DOG":
            # Keep string value as-is for "__NEW__" marker; else coerce to int
            return self.handle_dog_selection(session, value)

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
                text=("DOGGY ไม่สามารถเข้าใจได้ ลองระบุอาการได้ตามตัวอย่าง เช่น\n"
                      "- หมาอาเจียน 3 ครั้ง ซึม ไม่กินข้าว\n\n"
                      "DOGGY จะประเมินให้อัตโนมัติ 🐾"),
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
            # Nothing matches, nothing to ask → UNKNOWN (ไม่เดาเป็น GREEN เพื่อความปลอดภัย)
            # หลักการ Over-triage > Under-triage: ถ้าไม่แน่ใจ ให้แจ้งว่าไม่สามารถประเมินได้
            # และแนะนำพบสัตวแพทย์โดยตรง แทนที่จะบอกว่า "ไม่เร่งด่วน" ซึ่งอาจเป็นอันตราย
            session.state = "DONE"
            self.db.commit()
            return DialogueStep(
                kind="result",
                text="ระบบยังไม่สามารถประเมินอาการนี้ได้",
                data={
                    "triage_level": "UNKNOWN",
                    "disease": "Unknown",
                    "rule_code": "",
                    "recommendation": (
                        "ระบบยังไม่ครอบคลุมอาการที่คุณระบุ หรือข้อมูลไม่เพียงพอ "
                        "ต่อการประเมินความเร่งด่วน เพื่อความปลอดภัยของน้องหมา "
                        "แนะนำปรึกษาสัตวแพทย์โดยตรงเพื่อการวินิจฉัย"
                    ),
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
