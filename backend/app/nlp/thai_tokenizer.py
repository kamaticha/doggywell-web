"""
Thai NLP — tokenize user input and extract symptom keywords.

Uses PyThaiNLP (newmm) for tokenization, then performs:
  1. Multi-word phrase matching (longest-first scan)
  2. Fallback to tokenized unigram/bigram matching
"""
from __future__ import annotations
import re
from typing import Iterable

try:
    from pythainlp.tokenize import word_tokenize
    _HAS_PYTHAINLP = True
except Exception:  # pragma: no cover — fallback for environments without PyThaiNLP
    _HAS_PYTHAINLP = False

    def word_tokenize(text: str, engine: str = "newmm") -> list[str]:
        # naive fallback: split on non-Thai boundaries
        return re.findall(r"[฀-๿]+|[A-Za-z0-9]+", text)


from .symptom_dict import THAI_SYMPTOM_DICT


# Disambiguation: if the surface form IS followed by any of these strings,
# it's probably a different meaning than the symptom.
# e.g. "หอบมาก" normally = heavy panting, but "หอบมากกว่า 1 ชม" = "panting MORE THAN 1 hr"
_FALSE_MATCH_SUFFIXES = {
    "หอบมาก": ["กว่า", "ที่สุด"],   # "หอบมากกว่า", "หอบมากที่สุด" = ไม่ใช่ severity
}


def tokenize_th(text: str) -> list[str]:
    """Tokenize Thai text (returns list of tokens)."""
    text = text.strip()
    if not text:
        return []
    return word_tokenize(text, engine="newmm")


def _normalize(s: str) -> str:
    return re.sub(r"\s+", "", s)


def extract_symptoms(text: str) -> list[str]:
    """
    Extract canonical symptom codes from free-text Thai input.
    Strategy: longest-phrase-first substring match on the full dictionary.
    """
    if not text:
        return []
    hits: list[str] = []
    seen: set[str] = set()
    normalized = _normalize(text)

    # Sort surface forms longest-first so "อาเจียนเลือด" wins over "อาเจียน"
    phrases = sorted(THAI_SYMPTOM_DICT.keys(), key=len, reverse=True)
    for phrase in phrases:
        norm_phrase = _normalize(phrase)
        if norm_phrase not in normalized:
            continue

        # Disambiguation: if this phrase is immediately followed by
        # a false-match suffix, skip this occurrence.
        bad_suffixes = _FALSE_MATCH_SUFFIXES.get(phrase, [])
        if bad_suffixes:
            # find all occurrences and check if ANY is a "real" one
            idx = 0
            is_real_match = False
            while True:
                pos = normalized.find(norm_phrase, idx)
                if pos == -1:
                    break
                tail = normalized[pos + len(norm_phrase):]
                if not any(tail.startswith(s) for s in bad_suffixes):
                    is_real_match = True
                    break
                idx = pos + 1
            if not is_real_match:
                continue

        canonical = THAI_SYMPTOM_DICT[phrase]
        if canonical not in seen:
            seen.add(canonical)
            hits.append(canonical)
    return hits


def contains_any(text: str, phrases: Iterable[str]) -> bool:
    """Quick helper used by rule conditions ('any of these words appears')."""
    norm = _normalize(text)
    return any(_normalize(p) in norm for p in phrases)
