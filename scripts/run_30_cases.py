"""
Run all 30 test scenarios through the rule engine (standalone, no DB needed).

Produces a report:
    - Pass / Fail per TC
    - Confusion matrix (RED/ORANGE/YELLOW/GREEN)
    - Simple accuracy / per-level F1
"""
import sys
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT))

from app.rules.engine import RuleEngine, EvaluationContext
from app.rules.vtl_rules import DEFAULT_RULES
from app.nlp.thai_tokenizer import extract_symptoms
from scripts.test_cases import TEST_CASES


def run_one(tc: dict) -> dict:
    symptoms = extract_symptoms(tc["text"])
    ctx = EvaluationContext(
        symptoms=set(symptoms),
        answers=tc.get("answers", {}),
        dog_facts=tc.get("dog", {}),
    )
    engine = RuleEngine(DEFAULT_RULES)
    best, candidates = engine.evaluate(ctx)

    if best:
        actual_level = best.triage_level
        actual_disease = best.disease
        rule_code = best.rule_code
    elif candidates:
        # Pick highest-severity candidate when info is incomplete
        severity = {"RED": 0, "ORANGE": 1, "YELLOW": 2, "GREEN": 3}
        c = min(candidates, key=lambda x: severity[x.triage_level])
        actual_level = c.triage_level
        actual_disease = c.disease
        rule_code = c.rule_code + " (partial)"
    else:
        actual_level = "GREEN"
        actual_disease = "Unknown"
        rule_code = "-"

    return dict(
        id=tc["id"],
        expected_level=tc["level"],
        actual_level=actual_level,
        expected_disease=tc["disease"],
        actual_disease=actual_disease,
        rule=rule_code,
        symptoms=symptoms,
        match=actual_level == tc["level"],
    )


def main():
    results = [run_one(tc) for tc in TEST_CASES]

    # Print per-case
    print(f"{'TC':5} {'Expect':8} {'Actual':8} {'Match':5} {'Rule':20} {'Symptoms'}")
    print("-" * 100)
    for r in results:
        mark = "✅" if r["match"] else "❌"
        print(f"{r['id']:5} {r['expected_level']:8} {r['actual_level']:8} {mark:5} "
              f"{r['rule']:20} {','.join(r['symptoms'])}")

    # Metrics
    total = len(results)
    correct = sum(r["match"] for r in results)
    print("\n" + "=" * 70)
    print(f"Accuracy: {correct}/{total} = {correct/total:.1%}")

    # Confusion matrix
    levels = ["RED", "ORANGE", "YELLOW", "GREEN"]
    cm = {e: Counter() for e in levels}
    for r in results:
        cm[r["expected_level"]][r["actual_level"]] += 1

    print("\nConfusion Matrix (rows = expected, cols = actual)")
    print(f"{'':10} " + " ".join(f"{c:>8}" for c in levels))
    for e in levels:
        print(f"{e:10} " + " ".join(f"{cm[e][a]:>8}" for a in levels))

    # Per-level F1
    print("\nPer-level metrics:")
    for L in levels:
        tp = sum(1 for r in results if r["expected_level"] == L and r["actual_level"] == L)
        fp = sum(1 for r in results if r["expected_level"] != L and r["actual_level"] == L)
        fn = sum(1 for r in results if r["expected_level"] == L and r["actual_level"] != L)
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
        print(f"  {L:7}  P={prec:.2f}  R={rec:.2f}  F1={f1:.2f}")


if __name__ == "__main__":
    main()
