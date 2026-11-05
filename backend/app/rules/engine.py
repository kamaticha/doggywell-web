"""
Rule Engine (VTL-style pattern matching)
========================================
Pure-Python evaluator that takes:
    - A set of extracted symptoms   (from NLP)
    - A set of context facts        (dog attributes: age, vaccinated, breed-flag…)
    - A set of answers              (collected during dialogue)
and produces, against a list of VTLRule objects:
    - Candidate rules that still MAY match (missing-info-tolerant)
    - A single BEST match (if any) with its triage level
    - Pending questions required to disambiguate

Condition grammar
-----------------
{"type": "symptom",  "key": "bloody_vomit"}                           # present
{"type": "symptom",  "key": "bloody_vomit", "op": "absent"}           # not present
{"type": "any_symptom", "keys": ["seizure", "unconscious"]}           # any of
{"type": "answer",   "key": "Q_AGE_MONTHS", "op": "lt",  "value": 6}
{"type": "answer",   "key": "Q_VACCINATED", "op": "eq",  "value": "no"}
{"type": "context",  "key": "is_brachycephalic", "op": "eq", "value": true}
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Iterable


@dataclass
class EvaluationContext:
    symptoms: set[str] = field(default_factory=set)
    answers: dict[str, Any] = field(default_factory=dict)
    dog_facts: dict[str, Any] = field(default_factory=dict)

    def copy(self) -> "EvaluationContext":
        return EvaluationContext(
            symptoms=set(self.symptoms),
            answers=dict(self.answers),
            dog_facts=dict(self.dog_facts),
        )


@dataclass
class RuleResult:
    rule_code: str
    disease: str
    triage_level: str
    recommendation_th: str
    matched_conditions: int = 0
    missing_questions: list[str] = field(default_factory=list)
    status: str = "match"   # "match" | "candidate" | "fail"


_OPS = {
    "eq": lambda a, b: a == b,
    "ne": lambda a, b: a != b,
    "lt": lambda a, b: a is not None and a < b,
    "le": lambda a, b: a is not None and a <= b,
    "gt": lambda a, b: a is not None and a > b,
    "ge": lambda a, b: a is not None and a >= b,
    "in": lambda a, b: a in b,
}


def _eval_condition(cond: dict, ctx: EvaluationContext) -> str:
    """Return 'pass' | 'fail' | 'unknown' (missing info)."""
    ctype = cond.get("type")

    if ctype == "symptom":
        key = cond["key"]
        op = cond.get("op", "present")
        present = key in ctx.symptoms
        if op == "present":
            return "pass" if present else "fail"
        if op == "absent":
            return "fail" if present else "pass"
        return "fail"

    if ctype == "any_symptom":
        keys = cond.get("keys", [])
        return "pass" if any(k in ctx.symptoms for k in keys) else "fail"

    if ctype == "answer":
        key = cond["key"]
        if key not in ctx.answers:
            return "unknown"
        op = cond.get("op", "eq")
        return "pass" if _OPS[op](ctx.answers[key], cond.get("value")) else "fail"

    if ctype == "context":
        key = cond["key"]
        if key not in ctx.dog_facts:
            return "unknown"
        op = cond.get("op", "eq")
        return "pass" if _OPS[op](ctx.dog_facts[key], cond.get("value")) else "fail"

    return "fail"


class RuleEngine:
    """
    Rule set is a list of plain dicts (shape = VTLRule columns).
    Rules are evaluated in priority order (lower first). CRITICAL rules override.
    """

    def __init__(self, rules: list[dict]):
        # sort by priority then by triage severity
        severity = {"RED": 0, "ORANGE": 1, "YELLOW": 2, "GREEN": 3}
        self.rules = sorted(
            rules,
            key=lambda r: (r.get("priority", 5), severity.get(r.get("triage_level", "GREEN"), 9)),
        )

    def evaluate(self, ctx: EvaluationContext) -> tuple[RuleResult | None, list[RuleResult]]:
        """
        Returns (best_match, candidates_awaiting_questions).

        best_match     : the first fully-passing rule (highest priority).
        candidates     : rules that didn't fail outright but need more answers.
        """
        candidates: list[RuleResult] = []
        for rule in self.rules:
            missing: list[str] = []
            failed = False
            matched = 0
            for cond in rule.get("conditions", []):
                verdict = _eval_condition(cond, ctx)
                if verdict == "fail":
                    failed = True
                    break
                if verdict == "pass":
                    matched += 1
                elif verdict == "unknown":
                    # The question that would resolve this condition
                    q = cond.get("question_code") or _derive_question(cond)
                    if q:
                        missing.append(q)
            if failed:
                continue

            if not missing:
                return (
                    RuleResult(
                        rule_code=rule["code"],
                        disease=rule.get("disease", ""),
                        triage_level=rule["triage_level"],
                        recommendation_th=rule.get("recommendation_th", ""),
                        matched_conditions=matched,
                        status="match",
                    ),
                    [],
                )

            # Partial — still viable but needs answers
            candidates.append(
                RuleResult(
                    rule_code=rule["code"],
                    disease=rule.get("disease", ""),
                    triage_level=rule["triage_level"],
                    recommendation_th=rule.get("recommendation_th", ""),
                    matched_conditions=matched,
                    missing_questions=missing,
                    status="candidate",
                )
            )

        return (None, candidates)

    def next_question(self, candidates: list[RuleResult]) -> str | None:
        """Pick the next question that unlocks the most candidates."""
        if not candidates:
            return None
        counts: dict[str, int] = {}
        for c in candidates:
            for q in c.missing_questions:
                counts[q] = counts.get(q, 0) + 1
        if not counts:
            return None
        # most-asked across candidates, ties → first candidate's order
        return max(counts.items(), key=lambda kv: kv[1])[0]


def _derive_question(cond: dict) -> str:
    """Fallback: if a condition didn't list its question code explicitly."""
    if cond.get("type") == "answer":
        return cond.get("key", "")
    if cond.get("type") == "context":
        return f"Q_CTX_{cond.get('key','').upper()}"
    return ""
