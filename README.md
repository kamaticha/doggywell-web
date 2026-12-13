# DOGGYWELL

ระบบคัดกรองอาการสุนัขเบื้องต้นบน LINE Official Account ด้วย Veterinary Triage List

---

## เกี่ยวกับโครงงาน

DOGGYWELL เป็นระบบคัดกรองความเร่งด่วนของอาการสุนัขเบื้องต้นที่ทำงานบน LINE Official Account เพื่อช่วยให้เจ้าของสุนัขตัดสินใจได้ว่าควรรีบพาน้องหมาไปโรงพยาบาลสัตว์ทันที หรือดูอาการที่บ้านได้ ระบบใช้แนวคิด Veterinary Triage List (VTL) ของ Ruys และคณะ (2012) ร่วมกับการประมวลผลภาษาธรรมชาติภาษาไทย

โครงงานนี้เป็นส่วนหนึ่งของวิชา CS403 โครงงานทางวิทยาการคอมพิวเตอร์ 2 สาขาวิทยาการคอมพิวเตอร์ คณะวิทยาศาสตร์และเทคโนโลยี มหาวิทยาลัยธรรมศาสตร์ ปีการศึกษา 2568

### ผู้จัดทำ

- ผู้พัฒนา: นางสาวอทิชา สุดสวนศรี
- อาจารย์ที่ปรึกษา: อ.ดร.ภัคพร เสาร์ฝั้น

---

## วัตถุประสงค์

1. พัฒนาระบบคัดกรองอาการสุนัขเบื้องต้นบน LINE Official Account ที่ใช้งานง่าย ไม่ต้องติดตั้งแอปพลิเคชันใหม่
2. ประยุกต์ Veterinary Triage List (VTL) เป็นอัลกอริทึมคัดกรองสำหรับสุนัข ร่วมกับการประมวลผลภาษาธรรมชาติภาษาไทย
3. ประเมินความถูกต้องของระบบในการจำแนกระดับความเร่งด่วน โดยมีเป้าหมาย Accuracy อย่างน้อยร้อยละ 70 และ Under-triage ของเคส RED ไม่เกินร้อยละ 10
4. ประเมินการยอมรับของผู้ใช้ด้วย Likert 5 ระดับ เป้าหมายคะแนนเฉลี่ยอย่างน้อย 3.80

---

## คุณสมบัติของระบบ

### การคัดกรองอาการผ่านแชท

ผู้ใช้สามารถพิมพ์อาการสุนัขเป็นภาษาไทยธรรมดาในแชท LINE รองรับทั้งภาษาเขียนและภาษาปากที่คนไทยใช้ในชีวิตประจำวัน ระบบประมวลผลด้วย PyThaiNLP ร่วมกับพจนานุกรมอาการที่สร้างขึ้นเองครอบคลุม 26 อาการ หากข้อมูลไม่เพียงพอ ระบบจะส่ง Quick Reply เพื่อเก็บข้อมูลเพิ่มเติม

### การจำแนกระดับความเร่งด่วน 5 ระดับ

| ระดับ | เวลาแนะนำ |
|---|---|
| RED (ฉุกเฉิน) | พาไปโรงพยาบาลสัตว์ทันที |
| ORANGE (เร่งด่วน) | ภายใน 2-4 ชั่วโมง |
| YELLOW (ควรไปพบ) | ภายใน 24 ชั่วโมง |
| GREEN (ไม่เร่งด่วน) | ดูแลที่บ้าน สังเกตอาการ |
| UNKNOWN (ประเมินไม่ได้) | แนะนำให้พบสัตวแพทย์โดยตรง |

ระดับ UNKNOWN ถูกเพิ่มเข้ามาตามหลัก Over-triage > Under-triage เพื่อป้องกันกรณีที่ระบบตอบ GREEN แก่อาการที่อยู่นอกขอบเขต ซึ่งอาจเป็นอันตรายต่อสัตว์

### การค้นหาโรงพยาบาลสัตว์ใกล้เคียง

เมื่อผลประเมินเป็น RED หรือ ORANGE ระบบจะแสดงปุ่มลัดค้นหาโรงพยาบาลสัตว์ใกล้ตัว โดยดึงข้อมูลจาก OpenStreetMap ผ่าน Overpass API ในรัศมี 5 กิโลเมตร (ขยายเป็น 10 กิโลเมตรหากไม่พบ) แสดงผลเป็นแผนที่ด้วย Leaflet.js พร้อมข้อมูลและปุ่มนำทางไปยัง Google Maps

### การบันทึกและดูประวัติการประเมิน

ระบบบันทึกผลการประเมินทุกครั้งโดยใช้ Snapshot Pattern คือเก็บ matched_rule_code, suspected_disease และ triage_level ไว้ในแถวนั้นโดยตรง ทำให้ประวัติเก่ายังคงถูกต้องแม้สัตวแพทย์จะมาแก้ไขกฎในภายหลัง ผู้ใช้สามารถดูย้อนหลังและนำไปแสดงกับสัตวแพทย์ได้

### คลังความรู้ (Knowledge Base)

บทความเกี่ยวกับ 3 โรคหลักที่ระบบรองรับ พร้อมคำแนะนำการปฐมพยาบาลเบื้องต้น แสดงผ่านหน้า LIFF Web App

---

## ขอบเขตโรคที่รองรับ

ระบบเวอร์ชันปัจจุบันครอบคลุม 3 โรคหลักที่พบบ่อยในสุนัขไทย รวมถึงกฎฉุกเฉินสากล (CRITICAL)

| กลุ่มโรค | ชื่อทางวิทยาศาสตร์ | จำนวนกฎ |
|---|---|:---:|
| CRITICAL (ชัก หมดสติ) | Universal emergency rules | 2 |
| โรคลำไส้อักเสบติดเชื้อ | Canine Parvovirus | 14 |
| โรคลมแดด | Heat Stroke | 13 |
| โรคจากเห็บและหมัด | Ehrlichiosis + Flea Allergy Dermatitis | 12 |
| รวม | | 41 |

กฎทั้ง 41 ข้อได้รับการตรวจทานและยืนยันความถูกต้องทางคลินิกโดย สพ.ญ. กานต์พิชชา บรรดิ สัตวแพทย์ที่ปรึกษาโครงงาน

หากผู้ใช้พิมพ์อาการที่อยู่นอกขอบเขต 3 โรคนี้ (เช่น โรคฟัน โรคตา โรคไต) ระบบจะแสดงผลเป็น UNKNOWN พร้อมแนะนำให้ปรึกษาสัตวแพทย์โดยตรง

---

## สถาปัตยกรรมระบบ

ระบบออกแบบเป็นแบบ 3-tier architecture ประกอบด้วย

### ชั้นที่ 1: User Interface (LINE)

- Rich Menu
- Quick Reply
- Flex Message
- LIFF 3 หน้า (My Profile, Find Vet, Knowledge Base)

### ชั้นที่ 2: Backend (FastAPI + Python)

- Webhook Handler รับข้อความจาก LINE
- NLP Pipeline (PyThaiNLP + 26 อาการ)
- Rule Engine (41 กฎ priority-based)
- Response Builder (Flex Message generator)
- Session Manager (dialogue state)

### ชั้นที่ 3: Database (PostgreSQL 18)

ระบบใช้ PostgreSQL 18 ผ่าน SQLAlchemy 2.0 ORM มีทั้งหมด 9 ตาราง

| ตาราง | หน้าที่ |
|---|---|
| users | ข้อมูลผู้ใช้ LINE |
| dogs | ข้อมูลสุนัข |
| dialogue_sessions | state การถาม-ตอบ |
| assessments | ประวัติการประเมิน (snapshot pattern) |
| symptom_terms | พจนานุกรม 26 อาการ |
| vtl_rules | 41 กฎ VTL |
| questions | คลังคำถาม Quick Reply |
| vet_hospitals | cache ข้อมูลโรงพยาบาลสัตว์ |
| system_logs | event log |

### บริการภายนอก

- LINE Messaging API สำหรับรับส่งข้อความ
- OpenStreetMap + Overpass API สำหรับค้นหาโรงพยาบาลสัตว์
- Render.com สำหรับ deploy backend และ PostgreSQL

---

## เทคโนโลยีที่ใช้

### Backend

- Python 3.11
- FastAPI 0.109
- SQLAlchemy 2.0
- PostgreSQL 18
- PyThaiNLP (newmm tokenizer)
- line-bot-sdk 3.x

### Frontend (LIFF)

- @line/liff 2.x
- Leaflet.js (แผนที่)
- Custom CSS (ธีมสีน้ำตาลโกโก้)

### Testing

- pytest + pytest-asyncio

### Deployment

- Render.com (free tier)
- GitHub Auto-deploy (push to main → auto deploy)

---

## โครงสร้างโปรเจกต์

```
DoggyWell/
├── web/
│   ├── backend/
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── api/
│   │   │   │   ├── webhook.py
│   │   │   │   ├── assessments.py
│   │   │   │   ├── vets.py
│   │   │   │   └── schemas.py
│   │   │   ├── db/
│   │   │   │   ├── session.py
│   │   │   │   ├── init_db.py
│   │   │   │   └── seed_all.py
│   │   │   ├── models/
│   │   │   ├── nlp/
│   │   │   │   ├── thai_tokenizer.py
│   │   │   │   ├── symptom_dict.py
│   │   │   │   └── thai_context.py
│   │   │   ├── rules/
│   │   │   │   ├── engine.py
│   │   │   │   └── vtl_rules.py
│   │   │   └── services/
│   │   │       ├── dialogue_manager.py
│   │   │       └── line_messages.py
│   │   ├── tests/
│   │   │   └── test_rules.py
│   │   ├── requirements.txt
│   │   ├── Procfile
│   │   └── runtime.txt
│   └── liff/
│       ├── profile/
│       ├── findvet/
│       └── knowledge/
├── diagrams/
├── docs/
└── README.md
```

---

## การติดตั้งและใช้งาน

### ความต้องการระบบ

- Python 3.11 ขึ้นไป
- PostgreSQL 15 ขึ้นไป
- Node.js 18 ขึ้นไป (สำหรับ LIFF)
- บัญชี LINE Developers
- บัญชี Render.com (สำหรับ deploy)

### การติดตั้งในเครื่อง (Local Setup)

```bash
# 1. Clone repository
git clone https://github.com/kamaticha/doggywell-web.git
cd doggywell-web/backend

# 2. สร้าง virtual environment
python3.11 -m venv .venv
source .venv/bin/activate

# 3. ติดตั้ง dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 4. ตั้งค่า environment variables
cp .env.example .env
# แก้ไข .env ใส่ค่าที่จำเป็น

# 5. สร้างตารางและ seed ข้อมูล
python -m app.db.init_db
python -m app.db.seed_all

# 6. รัน server
uvicorn app.main:app --reload --port 8000
```

### Environment Variables

```
DATABASE_URL=postgresql://user:pass@localhost:5432/doggywell_db
LINE_CHANNEL_ACCESS_TOKEN=your_token_here
LINE_CHANNEL_SECRET=your_secret_here
LIFF_ID_PROFILE=1234567890-ABCdef
LIFF_ID_FINDVET=1234567890-GHIjkl
LIFF_ID_KNOWLEDGE=1234567890-MNOpqr
OVERPASS_API_URL=https://overpass-api.de/api/interpreter
```

### การรัน Test

```bash
cd backend
pytest tests/test_rules.py -v
```

---

## การทำงานของ Rule Engine

Rule Engine ออกแบบเป็นแบบ Priority-based Forward-chaining ทำงาน 8 ขั้นตอน

1. รับข้อความจาก LINE Webhook พร้อมยืนยัน X-Line-Signature
2. ตัดคำด้วย PyThaiNLP (newmm tokenizer)
3. สกัดอาการโดยเทียบกับตาราง symptom_terms 26 อาการ
4. จัดลำดับกฎ 41 ข้อตาม priority (CRITICAL=1 ถึง GREEN=5)
5. Evaluate เงื่อนไขแต่ละกฎ ให้ verdict เป็น pass/fail/unknown
6. หากขาดข้อมูล ส่ง Quick Reply ถามเพิ่มด้วย greedy max-coverage
7. คืน best_match เป็นระดับความเร่งด่วนและโรคที่สงสัย
8. บันทึกผลการประเมินลงตาราง assessments แบบ snapshot

### ตัวอย่างโครงสร้างกฎ (R-PARVO-1)

```python
dict(
    code="R-PARVO-1",
    disease="Parvovirus",
    triage_level="RED",
    priority=2,
    conditions=[
        {"type": "symptom", "key": "bloody_vomit"},
        {"type": "symptom", "key": "bloody_diarrhea"},
        {"type": "answer", "key": "Q_AGE_MONTHS", "op": "lt", "value": 12},
        {"type": "answer", "key": "Q_VACCINATED", "op": "eq", "value": "no"},
        {"type": "answer", "key": "Q_CAN_EAT", "op": "eq", "value": "no"},
    ],
    recommendation_th="สงสัย Canine Parvovirus...",
    reference_citation="Decaro & Buonavoglia 2012; AAHA Parvovirus guidelines",
)
```

---

## ผลการประเมินระบบ

การทดสอบดำเนินการกับผู้ใช้จริงจำนวน 10 คน ผ่านชุดทดสอบ 20 เคส รวมทั้งสิ้น 200 ข้อมูลการประเมิน โดยเฉลยโดย สพ.ญ. กานต์พิชชา บรรดิ

### ด้านความถูกต้อง

| ตัวชี้วัด | เป้าหมาย | ผลที่ได้ |
|---|:---:|:---:|
| Overall Accuracy | ≥ 70% | 98.50% |
| Recall กลุ่ม RED | ≥ 85% | 100% |
| Recall กลุ่ม ORANGE | ≥ 75% | 95% |
| Recall กลุ่ม YELLOW | - | 100% |
| Recall กลุ่ม GREEN | - | 97.50% |
| Under-triage ของ RED | ≤ 10% | 0% |

ผลลัพธ์ที่สำคัญคือ Recall ของกลุ่ม RED ได้ร้อยละ 100 หมายความว่าไม่มีเคสฉุกเฉินใดที่ระบบประเมินต่ำกว่าระดับจริง ซึ่งสอดคล้องกับหลักการ Over-triage > Under-triage ของ Mackway-Jones (2014)

### ด้านการยอมรับของผู้ใช้

| ตัวชี้วัด | เป้าหมาย | ผลที่ได้ |
|---|:---:|:---:|
| Likert เฉลี่ยรวม | ≥ 3.80 | 4.76 / 5 |
| Completion Rate | ≥ 80% | 100% |
| Behavioral Intention (ตอบ "แน่นอน") | - | 9 จาก 10 คน |

---

## ตัวอย่างการใช้งาน

### กรณีที่ 1: CRITICAL (ชัก)

```
ผู้ใช้: หมาฉันชัก

ระบบ: ผลประเมิน: ฉุกเฉิน (RED)
       อาการที่ตรวจพบ: ชัก (seizure)
       คำแนะนำ: พาไปโรงพยาบาลสัตว์ทันที
       Rule: CRITICAL-1
```

### กรณีที่ 2: Canine Parvovirus (RED พร้อม Quick Reply flow)

```
ผู้ใช้: ลูกหมาอ้วกเลือด ถ่ายเลือด

ระบบ: สุนัขอายุประมาณกี่เดือน?
ผู้ใช้: < 6 เดือน

ระบบ: ได้รับวัคซีนครบตามอายุไหม?
ผู้ใช้: ยังไม่ครบ

ระบบ: ยังกินอาหารได้ไหม?
ผู้ใช้: ไม่กินเลย

ระบบ: ผลประเมิน: ฉุกเฉิน (RED)
       สงสัย: Canine Parvovirus
       Rule: R-PARVO-1
       คำแนะนำ: พาไป รพ.สัตว์ ทันที กักแยกจากสุนัขตัวอื่น
```

### กรณีที่ 3: Flea Allergy Dermatitis (GREEN)

```
ผู้ใช้: หมาเกาคัน

ระบบ: ผลประเมิน: ไม่เร่งด่วน (GREEN)
       สงสัย: Flea Allergy Dermatitis
       Rule: G-TICK-3
       คำแนะนำ: ใช้ยากันเห็บหมัดทุกเดือน อาบน้ำสม่ำเสมอ
```

### กรณีที่ 4: UNKNOWN (นอกขอบเขต)

```
ผู้ใช้: หมาปวดฟัน

ระบบ: ไม่สามารถประเมินได้ / หรือตรวจจับคำดังกล่าวไม่ได้ 
       สถานะ: อาการอยู่นอกขอบเขต 3 โรคที่ระบบรองรับ ,ให้พิมพ์อาการใหม่อีกครั้ง
       คำแนะนำ: แนะนำปรึกษาสัตวแพทย์โดยตรง
```

---

## การทดลองใช้งาน

ทดลองใช้งานระบบได้โดยแอด LINE Official Account

- LINE ID: **@274ryjlp**
- หรือสแกน QR Code ที่รายงาน

---

## เอกสารประกอบ

- รายงานโครงงานฉบับสมบูรณ์ (บทที่ 1-5)
- ภาคผนวก ก: การเปิดเผยการใช้ Generative AI ในการพัฒนาโครงงาน
- ภาคผนวก ข: ตารางกฎ VTL ทั้ง 41 ข้อ
- ภาคผนวก ค: แบบประเมินและผลการทดสอบ
- ภาคผนวก ง: คู่มือการติดตั้งและพัฒนาต่อสำหรับนักพัฒนา
- ภาคผนวก จ: คู่มือการขยายและปรับปรุงระบบ
- ภาคผนวก ฉ: เครื่องมือและเทคโนโลยีที่ใช้

---

## License

โครงงานนี้เป็นส่วนหนึ่งของการศึกษาระดับปริญญาตรี สาขาวิทยาการคอมพิวเตอร์ มหาวิทยาลัยธรรมศาสตร์

Academic use only — Non-commercial
