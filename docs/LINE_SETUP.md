# 📱 LINE Channel Setup — DOGGYWELL

คู่มือเตรียม LINE Official Account + Messaging API + LIFF สำหรับใช้งานจริง

---

## 1. สมัคร LINE Business ID

1. ไปที่ https://account.line.biz/login
2. Login ด้วย LINE ส่วนตัว หรือสร้าง LINE Business ID ใหม่

---

## 2. สร้าง LINE Official Account (OA)

1. เข้า https://manager.line.biz/
2. กด **สร้างบัญชี** → เลือก "ฟรี Plan"
3. ตั้งชื่อบัญชี: `DOGGYWELL`
4. ประเภทธุรกิจ: Pet / Service

> ✅ ได้ **Basic ID** เช่น `@123abcde` → นี่คือ LINE ID ให้ user Add Friend

---

## 3. สร้าง Messaging API Channel

1. ไป https://developers.line.biz/console/
2. สร้าง **Provider** ชื่อ `DOGGYWELL Provider`
3. ใน provider กด **Create a Messaging API Channel**
4. กรอกข้อมูล (ชื่อ, คำอธิบาย, หมวดหมู่ Pet)
5. หลังสร้างเสร็จ ไปที่ tab **Messaging API**:
   - คัดลอก **Channel Access Token (long-lived)** → ใส่ใน `.env` → `LINE_CHANNEL_ACCESS_TOKEN`
6. ไป tab **Basic settings**:
   - คัดลอก **Channel Secret** → ใส่ใน `.env` → `LINE_CHANNEL_SECRET`

### 3.1 ปิด Auto-reply

- OA Manager → Settings → **Response settings**
- ปิด "Auto-response messages" (ไม่งั้นจะชนกับ webhook)
- เปิด "Webhooks" = ON

---

## 4. เปิด Webhook

### ระหว่าง Dev ใช้ **ngrok**

```bash
# เปิด backend
cd backend && uvicorn app.main:app --reload --port 8000

# อีก terminal: expose port 8000
ngrok http 8000
# → ได้ URL แบบ https://abc123.ngrok-free.app
```

กลับไปที่ Developer Console:
1. tab **Messaging API** → **Webhook URL** = `https://abc123.ngrok-free.app/webhook/line`
2. กด **Verify** → ควรเห็น Success
3. เปิด **Use webhook** = ON

---

## 5. สร้าง LIFF Apps (5 apps)

ใน Channel เดียวกัน → tab **LIFF** → **Add**

สร้าง 5 LIFF Apps:

| LIFF Name | Size | Endpoint URL |
|---|---|---|
| doggywell-profile    | Tall    | `https://<ngrok>/liff/profile/`     |
| doggywell-assessment | Full    | `https://<ngrok>/liff/assessment/`  |
| doggywell-history    | Tall    | `https://<ngrok>/liff/history/`     |
| doggywell-kb         | Tall    | `https://<ngrok>/liff/kb/`          |
| doggywell-findvet    | Full    | `https://<ngrok>/liff/findvet/`     |

Scopes ที่ต้องเปิด: `profile`, `openid`, `chat_message.write` (ไม่ต้องใช้ตอนนี้)

หลังสร้างจะได้ **LIFF ID** รูปแบบ `1234567890-abcdefgh` — ใส่ลง `.env`:
```env
LIFF_ID_PROFILE=1234567890-abcdefg1
LIFF_ID_ASSESSMENT=1234567890-abcdefg2
LIFF_ID_HISTORY=1234567890-abcdefg3
LIFF_ID_KB=1234567890-abcdefg4
LIFF_ID_FINDVET=1234567890-abcdefg5
```

และแก้ไฟล์ HTML แต่ละหน้า เปลี่ยน `LIFF_ID_XXX_HERE` → LIFF ID จริง (หรือใช้ `/api/config/liff` endpoint)

---

## 6. ตั้ง Rich Menu (เมนูด้านล่าง)

ที่ OA Manager → **Rich menu** → Create:

| ปุ่ม | Action | ลิงก์ |
|---|---|---|
| 🐶 โปรไฟล์      | URI | `https://liff.line.me/<LIFF_ID_PROFILE>` |
| 🩺 ประเมิน      | URI | `https://liff.line.me/<LIFF_ID_ASSESSMENT>` |
| 📋 ประวัติ      | URI | `https://liff.line.me/<LIFF_ID_HISTORY>` |
| 📚 ความรู้      | URI | `https://liff.line.me/<LIFF_ID_KB>` |
| 🏥 หาคลินิก     | URI | `https://liff.line.me/<LIFF_ID_FINDVET>` |
| 🔄 เริ่มใหม่    | Text | ส่งข้อความ "เริ่มใหม่" |

---

## 7. Serve LIFF Frontend

### Dev (local)
```bash
cd frontend/liff
python -m http.server 5500
# แล้ว ngrok http 5500 เพื่อให้ LIFF เรียกได้
```

หรือ **mount** เข้า FastAPI (สะดวกกว่า — 1 URL):

```python
# เพิ่มใน app/main.py
from fastapi.staticfiles import StaticFiles
app.mount("/liff", StaticFiles(directory="../frontend/liff", html=True), name="liff")
```

แล้วใช้ `https://<ngrok>/liff/profile/` เป็น LIFF endpoint ได้เลย

### Prod
- **Render.com**: Deploy backend เป็น Web Service → mount frontend ตามข้างบน
- **Vercel/Netlify**: Deploy frontend แยก, backend บน Render/Railway

---

## 8. ทดสอบ

1. ใน LINE แอป แสกน QR Code ของ OA (ใน OA Manager → Gain friends)
2. Add Friend → ควรเห็นข้อความต้อนรับ
3. พิมพ์ "อ้วก 3 ครั้ง ท้องเสียเลือด ซึม" → ควรเห็น Quick Reply
4. ลองเปิด LIFF ผ่านปุ่ม Rich Menu

---

## 🩹 Troubleshooting

| ปัญหา | สาเหตุ | แก้ |
|---|---|---|
| Webhook verify fail | ngrok ตาย / URL ผิด | restart ngrok แล้วเอา URL ใหม่ไปใส่ |
| Signature invalid | Channel Secret ผิด | copy ใหม่จาก Basic settings |
| LIFF ไม่โหลด | LIFF ID ผิด / scope ยังไม่ approve | เช็ค LIFF > Developing/Published |
| ส่งข้อความไม่ได้ | Reply token หมดอายุ | Reply token ใช้ได้แค่ 30 วินาที — webhook ต้องตอบเร็ว |
