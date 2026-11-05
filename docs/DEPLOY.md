# 🚀 Deployment Guide

## Local Development

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# แก้ค่าใน .env ให้ครบ (LINE token, LIFF IDs)

# Seed ฐานข้อมูล (rules, questions, symptom dict, test vets)
python ../scripts/seed.py

# Run
uvicorn app.main:app --reload --port 8000

# Expose ด้วย ngrok (อีก terminal)
ngrok http 8000
```

Frontend LIFF ถูก mount ที่ `/liff/*` ของ backend เลย — ไม่ต้องเปิด server แยก

Swagger docs: http://localhost:8000/docs

---

## Production — Render.com (ฟรี tier)

### 1. สร้าง Postgres (ฟรี 90 วัน / $7/เดือน)
- Render Dashboard → New → PostgreSQL
- Copy External Database URL → ใช้เป็น `DATABASE_URL` ใน env ของ web service

### 2. Web Service
- New → Web Service → connect GitHub repo
- Settings:
  - **Build command**: `pip install -r backend/requirements.txt`
  - **Start command**: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
  - **Environment**: Python 3.11
  - **Env vars**: ใส่ตาม `.env.example`
- หลัง deploy จะได้ URL แบบ `https://doggywell.onrender.com`
- เอาไปใส่ LINE Webhook URL + LIFF Endpoint

### 3. Seed data
Shell เข้า Render instance → `python scripts/seed.py`

---

## Alternative: Railway

```bash
# ลง railway CLI
npm i -g @railway/cli
railway login
railway init
railway add postgresql
railway up
```
