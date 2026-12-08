"""Pytest smoke tests for the rule engine."""
from app.rules import RuleEngine, EvaluationContext, DEFAULT_RULES
from app.nlp import extract_symptoms


def test_critical_seizure_overrides_all():
    ctx = EvaluationContext(symptoms={"seizure"})
    best, _ = RuleEngine(DEFAULT_RULES).evaluate(ctx)
    assert best is not None
    assert best.triage_level == "RED"
    assert best.rule_code.startswith("CRITICAL")


def test_classic_parvo_puppy():
    ctx = EvaluationContext(
        symptoms={"bloody_vomit", "bloody_diarrhea", "lethargy"},
        answers={
            "Q_AGE_MONTHS": 2,
            "Q_VACCINATED": "no",
            "Q_CAN_EAT": "no",
        },
    )
    best, _ = RuleEngine(DEFAULT_RULES).evaluate(ctx)
    assert best is not None
    assert best.triage_level == "RED"
    assert best.disease == "Parvovirus"


def test_tick_babesia():
    ctx = EvaluationContext(
        symptoms={"dark_urine"},
        answers={"Q_GUM_COLOR": "yellow", "Q_DARK_URINE": "yes"},
    )
    best, _ = RuleEngine(DEFAULT_RULES).evaluate(ctx)
    assert best is not None
    assert best.triage_level == "RED"
    assert best.disease == "TickBorne"


def test_nlp_extracts_bloody_vomit_before_vomit():
    """Longest-phrase-first should pick 'bloody_vomit' not just 'vomit'."""
    out = extract_symptoms("ลูกหมาอ้วกเลือด 3 ครั้ง")
    assert "bloody_vomit" in out


def test_nlp_colloquial_thai():
    out = extract_symptoms("น้องเซื่อง ขี้เหลว กินน้อยลง")
    assert "lethargy" in out
    assert "diarrhea" in out
    assert "loss_of_appetite" in out


def test_green_default_when_no_match():
    ctx = EvaluationContext(symptoms=set(), answers={})
    best, candidates = RuleEngine(DEFAULT_RULES).evaluate(ctx)
    # With no symptoms, nothing matches; candidates likely empty
    assert best is None


def test_unknown_when_out_of_scope_symptom():
    """อาการนอกขอบเขต (เช่น โรคฟัน โรคตา) → ไม่มี candidate → UNKNOWN fallback

    ในระบบจริง dialogue_manager จะ handle กรณีนี้โดยคืน triage_level='UNKNOWN'
    (เพิ่มขึ้นเพื่อความปลอดภัย ไม่ fallback เป็น GREEN ที่อาจอันตราย)
    Test นี้ยืนยันว่า Rule Engine คืน best=None และ candidates=[] เมื่อไม่มีกฎที่เข้า
    """
    # อาการ 'eye_swelling' ไม่มีในระบบ (3 โรคปัจจุบัน)
    ctx = EvaluationContext(symptoms={"eye_swelling_fake"}, answers={})
    best, candidates = RuleEngine(DEFAULT_RULES).evaluate(ctx)
    assert best is None
    assert candidates == []






