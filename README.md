# 🐕 DOGGYWELL — Web System

ระบบประเมินสุขภาพสุนัขเบื้องต้นด้วย AI ผ่าน LINE OA

## 🧰 Tech Stack

| Layer | Choice | เหตุผล |
|---|---|---|
| Backend | **FastAPI** (Python 3.11+) | PyThaiNLP เป็น Python-native, async, auto-doc (Swagger) |
| ORM | **SQLAlchemy 2.0** + Alembic | มาตรฐาน Python, migration ง่าย |
| Database | **SQLite** (dev) / **PostgreSQL** (prod) | SQLite = zero config สำหรับ dev, Postgres = production-ready |
| NLP | **PyThaiNLP** (newmm) | Thai tokenizer ที่แม่นที่สุด, open-source |
| LINE SDK | **line-bot-sdk** 3.x | official SDK |
| Frontend LIFF | **Vanilla HTML/CSS/JS** | ไม่มี build step → defense-friendly, แก้ง่าย |
| Deploy | **Render.com** / **Railway** (free tier) | รองรับ FastAPI + Postgres ฟรี |

## 📂 โครงสร้าง

```
web/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry
│   │   ├── core/                # config, security
│   │   ├── db/                  # engine, session
│   │   ├── models/              # SQLAlchemy models
│   │   ├── api/                 # routes
│   │   ├── services/            # dialogue manager, LINE
│   │   ├── rules/               # VTL rule engine
│   │   └── nlp/                 # Thai NLP + symptom dict
│   └── tests/
├── frontend/liff/               # 5 LIFF pages
├── docs/                        # setup guides
└── scripts/                     # seed data, test runner
```

## 🚀 Quick Start

```bash
# 1. Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # แล้วใส่ LINE token
python scripts/seed.py  # โหลด rules + question bank + 30 test cases
uvicorn app.main:app --reload

# 2. Expose กับ LINE webhook ผ่าน ngrok
ngrok http 8000
# เอา URL ไปใส่ใน LINE Developer Console → Webhook

# 3. Frontend LIFF
cd frontend/liff && python -m http.server 5500
# แล้ว register LIFF URL ใน LINE Developers
```

ดู `docs/LINE_SETUP.md` สำหรับขั้นตอนสร้าง LINE Channel

## 🧪 Test

```bash
pytest -v
python scripts/run_30_cases.py   # รัน 30 test scenarios
```
