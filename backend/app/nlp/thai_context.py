"""
Thai context/value extractor
============================
Parses free-text Thai for structured values that normally come from Quick Reply
answers — so if the owner already said them in the opening message, we skip
asking them.

Returns a dict keyed by question_code:
  {
    "Q_DURATION_HOT": 90,     # minutes exposed to heat
    "Q_AGE_MONTHS":   2,       # dog age in months
    "Q_VOMIT_FREQ":   3,       # vomiting count / 24h
    "Q_VACCINATED":   "no",    # from "ไม่ได้ฉีดวัคซีน"
    "Q_PANTING_TRIGGER": "heat",
    ...
  }

Only populates keys it is confident about — the dialogue manager will still
ask anything missing.
"""
from __future__ import annotations
import re


# ========== helpers ==========

# Thai numerals → Arabic
_THAI_DIGITS = str.maketrans("๐๑๒๓๔๕๖๗๘๙", "0123456789")

# Thai number words 0-10 (enough for duration + vomit count + age)
_THAI_NUM_WORDS = {
    "ศูนย์": 0, "หนึ่ง": 1, "สอง": 2, "สาม": 3, "สี่": 4,
    "ห้า": 5, "หก": 6, "เจ็ด": 7, "แปด": 8, "เก้า": 9, "สิบ": 10,
    "ครึ่ง": 0.5,
}


def _to_number(s: str) -> float | None:
    """Convert '3' / '๓' / 'สาม' → 3.0."""
    s = s.strip().translate(_THAI_DIGITS)
    try:
        return float(s)
    except ValueError:
        return _THAI_NUM_WORDS.get(s)


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.translate(_THAI_DIGITS)).strip()


# ========== duration (heat exposure) ==========

# Phrases that imply long heat exposure (no number needed)
_LONG_DURATION_PHRASES = [
    ("ทั้งวัน", 360),             # all day ≈ 6 hr
    ("ทั้งคืน", 360),
    ("ตั้งแต่เมื่อเช้า", 240),    # since morning ≈ 4 hr
    ("ตั้งแต่เช้า", 240),
    ("เมื่อเช้า", 180),           # this morning ≈ 3 hr ago
    ("เมื่อเที่ยง", 120),
    ("ตอนบ่าย", 120),
    ("หลายชั่วโมง", 180),         # several hours
]

# Phrases that imply very short exposure
_SHORT_DURATION_PHRASES = [
    ("เพิ่งเริ่ม", 10),
    ("เมื่อสักครู่", 10),
    ("สักครู่", 10),
    ("เมื่อกี้", 10),
]


def extract_duration_minutes(text: str) -> int | None:
    """Return exposure/onset duration in minutes, if the text mentions one."""
    t = _norm(text)

    # Phrase-based
    for phrase, mins in _LONG_DURATION_PHRASES:
        if phrase in t:
            return mins
    for phrase, mins in _SHORT_DURATION_PHRASES:
        if phrase in t:
            return mins

    # "ครึ่งชั่วโมง" / "ครึ่ง ชม" → handle BEFORE regex (else "ครึ่ง" gets eaten)
    if "ครึ่งชั่วโมง" in t or "ครึ่ง ชม" in t or "ครึ่งชม" in t:
        return 30

    # Pattern: "N ชั่วโมง[ครึ่ง]" or "N ชม[.]"
    m = re.search(r"(\d+(?:\.\d+)?|[฀-๿]{1,4})\s*(?:ชั่วโมง|ชม\.?|hr)(ครึ่ง)?", t)
    if m:
        n = _to_number(m.group(1))
        half = m.group(2) == "ครึ่ง"
        if n is not None:
            return int(n * 60 + (30 if half else 0))

    # Pattern: "N นาที"
    m = re.search(r"(\d+(?:\.\d+)?|[฀-๿]{1,4})\s*(?:นาที|min)", t)
    if m:
        n = _to_number(m.group(1))
        if n is not None:
            return int(n)

    return None


# ========== age ==========

def extract_age_months(text: str) -> int | None:
    """Return dog age in months if mentioned."""
    t = _norm(text)

    # "ลูกหมา" → < 6 months (map to midpoint)
    puppy_hint = any(w in t for w in ["ลูกหมา", "ลูกสุนัข", "ลูกหมาเล็ก"])

    # Special phrases first (regex below only matches digits/Thai-number-words)
    if "ครึ่งปี" in t:
        return 6
    if "ปีครึ่ง" in t and not re.search(r"\d+\s*ปีครึ่ง", t):
        return 18  # "1 ปีครึ่ง" handled by number regex

    # "N เดือน" — accept Arabic digits or a single Thai-number word
    m = re.search(r"(\d+(?:\.\d+)?|[฀-๿]{1,4})\s*เดือน", t)
    if m:
        n = _to_number(m.group(1))
        if n is not None:
            return int(n)

    # "N ปี[ครึ่ง]"
    m = re.search(r"(\d+(?:\.\d+)?|[฀-๿]{1,4})\s*ปี(ครึ่ง)?", t)
    if m:
        n = _to_number(m.group(1))
        half = m.group(2) == "ครึ่ง"
        if n is not None:
            return int(n * 12 + (6 if half else 0))

    # Note: เดิม "ลูกหมา" โดยไม่ระบุจำนวนจะ auto-set เป็น 3 เดือน
    # แต่ถูกเอาออกเพื่อให้บอทถาม Q_AGE_MONTHS กลับเสมอ
    # (puppy symptom ยังถูก extract ได้ตาม symptom dict — ใช้กับกฎที่เช็ค type: symptom)
    # ถ้าต้องการให้กลับไป auto เอา comment ด้านล่างออก:
    # if puppy_hint:
    #     return 3

    return None


# ========== vomit frequency ==========

def extract_vomit_frequency(text: str) -> int | None:
    """Return vomit count if 'อ้วก N ครั้ง' / 'อาเจียน N รอบ' present."""
    t = _norm(text)
    # Match: อ้วก/อาเจียน/แหวะ ... N ครั้ง/รอบ/หน
    patterns = [
        r"(?:อ้วก|อาเจียน|แหวะ|สำรอก)[^\d]{0,15}(\d+(?:\.\d+)?|[฀-๿]{1,4})\s*(?:ครั้ง|รอบ|หน)",
        r"(\d+(?:\.\d+)?|[฀-๿]{1,4})\s*(?:ครั้ง|รอบ|หน)\s*(?:อ้วก|อาเจียน|แหวะ)",
    ]
    for p in patterns:
        m = re.search(p, t)
        if m:
            n = _to_number(m.group(1))
            if n is not None:
                return int(n)

    # "อ้วกหลายครั้ง" / "อ้วกเยอะ" → assume 5+
    if re.search(r"(?:อ้วก|อาเจียน|แหวะ).{0,8}(หลายครั้ง|เยอะ|ไม่หยุด|ตลอด)", t):
        return 6

    return None


# ========== vaccination ==========

def extract_vaccination(text: str) -> str | None:
    t = _norm(text)
    if any(p in t for p in [
        "ไม่ได้ฉีดวัคซีน", "ไม่ฉีดวัคซีน", "ยังไม่ฉีด", "ไม่ได้ฉีด",
        "ยังไม่ครบ", "ยังไม่ได้ฉีด",
    ]):
        return "no"
    if any(p in t for p in [
        "ฉีดวัคซีนครบ", "วัคซีนครบ", "ฉีดครบ", "ฉีดวัคซีนแล้ว",
    ]):
        return "yes"
    return None


# ========== panting trigger ==========

def extract_panting_trigger(text: str) -> str | None:
    t = _norm(text)
    if any(p in t for p in ["วิ่งเล่น", "เพิ่งเล่น", "ออกกำลัง", "วิ่งมา", "เพิ่งวิ่ง"]):
        return "exercise"
    if any(p in t for p in ["กลางแดด", "อากาศร้อน", "ตากแดด", "อยู่ในรถ", "ติดอยู่ในรถ"]):
        return "heat"
    if any(p in t for p in ["ตื่นเต้น", "ดีใจ", "เครียด", "กลัว", "แพนิค"]):
        return "excitement"
    if any(p in t for p in ["หอบตลอดเวลา", "หอบตลอด", "หอบทั้งวัน"]):
        return "constant"
    if any(p in t for p in ["ไม่ทราบ", "ไม่รู้สาเหตุ", "ไม่รู้เพราะอะไร"]):
        return "unknown"
    return None


# ========== blood in stool ==========

def extract_blood_in_stool(text: str) -> str | None:
    t = _norm(text)
    if any(p in t for p in [
        "ท้องเสียเลือด", "ขี้เลือด", "ถ่ายเลือด", "อุจจาระมีเลือด",
        "ถ่ายมีเลือดปน", "ขี้แหลกเลือด",
    ]):
        return "yes"
    return None


# ========== master entry point ==========

def extract_context_answers(text: str) -> dict:
    """
    Scan free-text for any question_code we can pre-fill.

    Returns dict suitable for merging into DialogueSession.answers.
    """
    out: dict = {}

    d = extract_duration_minutes(text)
    if d is not None:
        out["Q_DURATION_HOT"] = d

    a = extract_age_months(text)
    if a is not None:
        out["Q_AGE_MONTHS"] = a

    v = extract_vomit_frequency(text)
    if v is not None:
        out["Q_VOMIT_FREQ"] = v

    vac = extract_vaccination(text)
    if vac is not None:
        out["Q_VACCINATED"] = vac

    pt = extract_panting_trigger(text)
    if pt is not None:
        out["Q_PANTING_TRIGGER"] = pt

    bl = extract_blood_in_stool(text)
    if bl is not None:
        out["Q_BLOOD_IN_STOOL"] = bl

    return out
