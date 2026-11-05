"""
Seed the database with:
  - default VTL rules
  - question bank
  - Thai symptom dictionary
  - sample vet hospitals (BKK + 24h clinics)

Usage:
    cd backend && python ../scripts/seed.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.db import SessionLocal, init_db
from app.models import VTLRule, Question, SymptomTerm, VetHospital
from app.rules.vtl_rules import DEFAULT_RULES, DEFAULT_QUESTIONS
from app.nlp.symptom_dict import DEFAULT_SYMPTOMS


SAMPLE_VETS = [
    dict(name="โรงพยาบาลสัตว์ทองหล่อ", address="เลขที่ 139 ซอยทองหล่อ 9", district="วัฒนา",
         province="กรุงเทพมหานคร", phone="02-712-6301", latitude=13.7347, longitude=100.5831,
         is_24h=True, accepts_emergency=True),
    dict(name="โรงพยาบาลสัตว์ทิพย์พิมาน", address="ถ.พหลโยธิน", district="ลาดพร้าว",
         province="กรุงเทพมหานคร", phone="02-513-1234", latitude=13.8129, longitude=100.5668,
         is_24h=True, accepts_emergency=True),
    dict(name="โรงพยาบาลสัตว์เกษตร", address="ถ.พหลโยธิน", district="จตุจักร",
         province="กรุงเทพมหานคร", phone="02-942-8756", latitude=13.8469, longitude=100.5696,
         is_24h=False, accepts_emergency=True),
    dict(name="คลินิกรักษาสัตว์ Pet Central", address="สุขุมวิท 71", district="วัฒนา",
         province="กรุงเทพมหานคร", phone="02-391-xxxx", latitude=13.7239, longitude=100.5876,
         is_24h=False, accepts_emergency=True),
    dict(name="โรงพยาบาลสัตว์มหาวิทยาลัยเกษตรศาสตร์", address="คณะสัตวแพทย์ ม.เกษตร",
         district="จตุจักร", province="กรุงเทพมหานคร", phone="02-561-xxxx",
         latitude=13.8465, longitude=100.5680, is_24h=True, accepts_emergency=True),
]


def main():
    init_db()
    db = SessionLocal()
    try:
        # Rules
        for r in DEFAULT_RULES:
            existing = db.query(VTLRule).filter(VTLRule.code == r["code"]).first()
            if existing:
                for k, v in r.items():
                    setattr(existing, k, v)
            else:
                db.add(VTLRule(**r))

        # Questions
        for q in DEFAULT_QUESTIONS:
            existing = db.query(Question).filter(Question.code == q["code"]).first()
            if existing:
                for k, v in q.items():
                    setattr(existing, k, v)
            else:
                db.add(Question(**q))

        # Symptom dictionary
        for s in DEFAULT_SYMPTOMS:
            existing = db.query(SymptomTerm).filter(SymptomTerm.canonical == s["canonical"]).first()
            if existing:
                for k, v in s.items():
                    setattr(existing, k, v)
            else:
                db.add(SymptomTerm(**s))

        # Vets
        for v in SAMPLE_VETS:
            existing = db.query(VetHospital).filter(VetHospital.name == v["name"]).first()
            if not existing:
                db.add(VetHospital(**v))

        db.commit()
        print(f"✅ Seeded: {len(DEFAULT_RULES)} rules, {len(DEFAULT_QUESTIONS)} questions, "
              f"{len(DEFAULT_SYMPTOMS)} symptom terms, {len(SAMPLE_VETS)} vet hospitals")
    finally:
        db.close()


if __name__ == "__main__":
    main()
