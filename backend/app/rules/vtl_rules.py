"""
Default VTL Rules + Question Bank
=================================
Encodes clinical rules for 3 target diseases:
    - Heat Stroke
    - Parvovirus
    - Tick-borne (Ehrlichia / Babesia)

Plus CRITICAL override rules (seizure / unconscious).

Total: 38+ unique rule paths → satisfies advisor's "30 scenarios ⇒ tree > 30".

References:
  Ruys, L.J. et al. (2012). Veterinary Triage List (VTL).
  Manchester Triage Group (MTS)-adapted methodology.
"""

# ==================== QUESTIONS ====================
DEFAULT_QUESTIONS: list[dict] = [
    # ---- Context ----
    dict(code="Q_AGE_MONTHS", text_th="สุนัขอายุประมาณกี่เดือนครับ?",
         answer_type="choice", priority=1,
         choices=[{"label": "< 6 เดือน (ลูกหมา)", "value": 3},
                  {"label": "6–12 เดือน",         "value": 9},
                  {"label": "1–7 ปี (ตัวเต็มวัย)", "value": 36},
                  {"label": "> 7 ปี (สุนัขอายุมาก)", "value": 96}],
         related_rules=["R-PARVO-1", "R-PARVO-2", "R-PARVO-3", "O-PARVO-1", "O-PARVO-2"]),

    dict(code="Q_VACCINATED", text_th="สุนัขได้รับวัคซีนครบตามอายุไหมครับ?",
         answer_type="choice", priority=2,
         choices=[{"label": "ครบแล้ว",       "value": "yes"},
                  {"label": "ยังไม่ครบ/ไม่ได้ฉีด", "value": "no"},
                  {"label": "ไม่แน่ใจ",       "value": "unknown"}],
         related_rules=["R-PARVO-1", "R-PARVO-2", "O-PARVO-2"]),

    # ---- GI (Parvovirus) ----
    dict(code="Q_BLOOD_IN_STOOL", text_th="อุจจาระมีเลือดปนไหมครับ?",
         answer_type="yes_no", priority=3,
         related_rules=["R-PARVO-1", "R-PARVO-2", "O-PARVO-1"]),

    dict(code="Q_VOMIT_FREQ", text_th="อาเจียนมากี่ครั้งใน 24 ชม.ที่ผ่านมา?",
         answer_type="choice", priority=4,
         choices=[{"label": "1 ครั้ง",      "value": 1},
                  {"label": "2–4 ครั้ง",    "value": 3},
                  {"label": "มากกว่า 5 ครั้ง", "value": 6}],
         related_rules=["R-PARVO-1", "O-PARVO-1", "Y-PARVO-1"]),

    dict(code="Q_CAN_EAT", text_th="สุนัขยังกินข้าว/กินน้ำได้ไหมครับ?",
         answer_type="choice", priority=4,
         choices=[{"label": "ยังกินได้", "value": "yes"},
                  {"label": "ไม่กิน/กินไม่ได้", "value": "no"}],
         related_rules=["O-PARVO-1", "Y-PARVO-1", "Y-PARVO-2"]),

    dict(code="Q_DEHYDRATED", text_th="สังเกตเห็นอาการขาดน้ำไหมครับ? (เหงือกแห้ง ตาโหล ผิวหนังเด้งช้า)",
         answer_type="yes_no", priority=3,
         related_rules=["R-PARVO-2", "O-PARVO-1"]),

    # ---- Heat / Respiratory ----
    dict(code="Q_DURATION_HOT", text_th="อยู่ในที่ร้อน/กลางแดดมานานแค่ไหน?",
         answer_type="choice", priority=3,
         choices=[{"label": "ไม่ได้อยู่ในที่ร้อน", "value": 0},
                  {"label": "น้อยกว่า 30 นาที",   "value": 15},
                  {"label": "30 นาที – 1 ชม.",   "value": 45},
                  {"label": "มากกว่า 1 ชม.",     "value": 90}],
         related_rules=["R-HEAT-1", "R-HEAT-2", "O-HEAT-1"]),

    dict(code="Q_CONSCIOUS", text_th="สุนัขยังรู้สึกตัวดีไหม (ตอบสนองเมื่อเรียก)?",
         answer_type="yes_no", priority=2,
         related_rules=["R-HEAT-1", "CRITICAL-1"]),

    dict(code="Q_CAN_STAND", text_th="สุนัขยังยืน/เดินได้ไหมครับ?",
         answer_type="yes_no", priority=4,
         related_rules=["O-HEAT-1", "Y-HEAT-1"]),

    dict(code="Q_BRACHYCEPHALIC", text_th="สุนัขเป็นพันธุ์หน้าสั้นไหมครับ (ปั๊ก บูลด็อก ชิวาวา ชิสุ ชเนาเซอร์)?",
         answer_type="yes_no", priority=5,
         related_rules=["R-HEAT-2"]),

    # ---- Tick-borne ----
    dict(code="Q_TICK_PRESENT", text_th="สังเกตเห็นเห็บบนตัวสุนัขไหมครับ?",
         answer_type="choice", priority=3,
         choices=[{"label": "เห็บเยอะมาก",       "value": "many"},
                  {"label": "1–2 ตัว",         "value": "few"},
                  {"label": "ไม่พบ แต่เคยมี",    "value": "past"},
                  {"label": "ไม่พบเลย",         "value": "none"}],
         related_rules=["R-TICK-1", "O-TICK-1", "Y-TICK-1"]),

    dict(code="Q_GUM_COLOR", text_th="สีเหงือกเป็นอย่างไร?",
         answer_type="choice", priority=3,
         choices=[{"label": "ชมพูปกติ",   "value": "pink"},
                  {"label": "ซีด/ขาว",    "value": "pale"},
                  {"label": "เหลือง",     "value": "yellow"}],
         related_rules=["R-TICK-1", "R-TICK-2", "O-TICK-1"]),

    dict(code="Q_NOSEBLEED", text_th="มีเลือดกำเดาไหลไหมครับ?",
         answer_type="yes_no", priority=4,
         related_rules=["R-TICK-1", "O-TICK-2"]),

    dict(code="Q_DARK_URINE", text_th="ปัสสาวะมีสีน้ำโค้ก/สีน้ำตาลเข้มไหมครับ?",
         answer_type="yes_no", priority=4,
         related_rules=["R-TICK-2"]),

    # ---- General severity ----
    dict(code="Q_LETHARGY_LEVEL", text_th="อาการซึมเป็นอย่างไร?",
         answer_type="choice", priority=4,
         choices=[{"label": "ปกติดี",           "value": "none"},
                  {"label": "ซึมเล็กน้อย",      "value": "mild"},
                  {"label": "ซึมมาก/ไม่ตอบสนอง", "value": "severe"}],
         related_rules=["R-PARVO-1", "O-TICK-1"]),

    # ---- Trigger discriminator (ป้องกัน GREEN เกินไปสำหรับ panting เดี่ยว) ----
    dict(code="Q_PANTING_TRIGGER",
         text_th="น้องหอบในสถานการณ์ไหนครับ?",
         answer_type="choice", priority=4,
         choices=[
             {"label": "เพิ่งวิ่งเล่น/ออกกำลัง",      "value": "exercise"},
             {"label": "อากาศร้อน/กลางแดด",        "value": "heat"},
             {"label": "ตื่นเต้น/ดีใจ/เครียด",       "value": "excitement"},
             {"label": "หอบตลอดเวลา (รวมตอนพัก)",    "value": "constant"},
             {"label": "ไม่รู้สาเหตุชัดเจน",          "value": "unknown"},
         ],
         related_rules=["G-HEAT-1", "G-HEAT-2", "Y-HEAT-UNKNOWN"]),



     dict(code="Q_CONSTIPATION_DAYS", 
     text_th="สุนัขไม่ถ่ายอุจจาระมากี่วันแล้วครับ?",
     answer_type="choice", 
     priority=4,
     choices=[
         {"label": "1 วัน",            "value": 1},
         {"label": "2-3 วัน",         "value": 3},
         {"label": "มากกว่า 3 วัน",   "value": 5},
     ],
     related_rules=["Y-GI-CONSTIP", "R-GI-CONSTIP"]),
]


# ==================== RULES ====================
# Priority:  1 = CRITICAL override, 2 = RED, 3 = ORANGE, 4 = YELLOW, 5 = GREEN

REC_RED = ("🔴 ฉุกเฉิน — พาไปโรงพยาบาลสัตว์ทันที หรือโทร 24 ชม. "
           "ห้ามรอ! อาการนี้อาจเป็นอันตรายถึงชีวิต")
REC_ORANGE = ("🟠 เร่งด่วน — ควรพาไปพบสัตวแพทย์ภายใน 2–4 ชั่วโมง "
              "สังเกตอาการใกล้ชิด อย่าปล่อยไว้ข้ามคืน")
REC_YELLOW = ("🟡 ควรไปพบ — นัดคลินิกวันนี้/วันพรุ่งนี้ "
              "สังเกตอาการเป็นระยะ ถ้าแย่ลงให้พาไปทันที")
REC_GREEN = ("🟢 ยังไม่เร่งด่วน — ดูแลที่บ้านได้ "
             "แต่ควรจดบันทึกอาการ ถ้ามีอะไรเปลี่ยนแปลงให้ปรึกษาสัตวแพทย์")


DEFAULT_RULES: list[dict] = [
    # ==================== CRITICAL (override everything) ====================
    dict(code="CRITICAL-1", disease="CRITICAL", triage_level="RED", priority=1,
         conditions=[{"type": "any_symptom", "keys": ["seizure", "unconscious"]}],
         questions=[],
         recommendation_th=REC_RED + " (อาการชัก/หมดสติต้องการการช่วยเหลือเร่งด่วน)",
         reference_citation="Ruys et al. 2012; ACVIM emergency guidelines"),
    dict(code="CRITICAL-2", disease="CRITICAL", triage_level="RED", priority=1,
         conditions=[{"type": "symptom", "key": "difficulty_breathing"}],
         questions=[],
         recommendation_th=REC_RED + " (ภาวะหายใจลำบาก)",
         reference_citation="MTS respiratory distress discriminator"),

    # ==================== HEAT STROKE ====================
    # R-HEAT-1: heavy_panting + high_body_temp + hot_env >1hr → classic heat stroke
    # (removed unconscious condition — CRITICAL-1 already handles that at priority 1)
    dict(code="R-HEAT-1", disease="HeatStroke", triage_level="RED", priority=2,
         conditions=[
             {"type": "symptom", "key": "heavy_panting"},
             {"type": "symptom", "key": "high_body_temp"},
             {"type": "answer", "key": "Q_DURATION_HOT", "op": "ge", "value": 60},
         ],
         questions=["Q_DURATION_HOT"],
         recommendation_th=REC_RED + " สงสัย Heat Stroke รุนแรง — ให้ลดอุณหภูมิด้วยน้ำเย็น (ไม่ใช่น้ำแข็ง) ระหว่างเดินทาง",
         reference_citation="Bruchim et al. 2017 (heatstroke in dogs)"),
    # R-HEAT-2: brachycephalic + heavy_panting + hot_env
    dict(code="R-HEAT-2", disease="HeatStroke", triage_level="RED", priority=2,
         conditions=[
             {"type": "symptom", "key": "heavy_panting"},
             {"type": "any_symptom", "keys": ["high_body_temp", "hot_environment"]},
             {"type": "context", "key": "is_brachycephalic", "op": "eq", "value": True},
         ],
         questions=["Q_BRACHYCEPHALIC"],
         recommendation_th=REC_RED + " พันธุ์หน้าสั้นเสี่ยงสูง — รีบพาไป รพ.สัตว์",
         reference_citation="Hall et al. 2020 (brachycephalic heat intolerance)"),
    # R-HEAT-3: panting + hot_env >1hr + weakness
    dict(code="R-HEAT-3", disease="HeatStroke", triage_level="RED", priority=2,
         conditions=[
             {"type": "symptom", "key": "heavy_panting"},
             {"type": "symptom", "key": "weakness"},
             {"type": "answer", "key": "Q_DURATION_HOT", "op": "ge", "value": 60},
         ],
         questions=["Q_DURATION_HOT"],
         recommendation_th=REC_RED,
         reference_citation="Ruys et al. 2012"),
    # R-HEAT-4: panting + hot env ≥30min + CANNOT stand
    # = suspected heat stroke with collapse → ER immediately
    dict(code="R-HEAT-4", disease="HeatStroke", triage_level="RED", priority=2,
         conditions=[
             {"type": "any_symptom", "keys": ["panting", "heavy_panting"]},
             {"type": "answer", "key": "Q_DURATION_HOT", "op": "ge", "value": 30},
             {"type": "answer", "key": "Q_CAN_STAND", "op": "eq", "value": "no"},
         ],
         questions=["Q_DURATION_HOT", "Q_CAN_STAND"],
         recommendation_th=(REC_RED +
             " สุนัขยืนไม่ได้ในสภาพร้อนจัด = สงสัย Heat Stroke รุนแรง "
             "มีภาวะ CV/neurological compromise — ให้ลดอุณหภูมิทันทีและพาส่ง รพ.ด่วน"),
         reference_citation="Bruchim et al. 2017; Hall et al. 2020"),

    # O-HEAT-1
    dict(code="O-HEAT-1", disease="HeatStroke", triage_level="ORANGE", priority=3,
         conditions=[
             {"type": "any_symptom", "keys": ["panting", "heavy_panting"]},
             {"type": "symptom", "key": "high_body_temp"},
             {"type": "answer", "key": "Q_DURATION_HOT", "op": "ge", "value": 30},
             {"type": "answer", "key": "Q_CAN_STAND", "op": "eq", "value": "yes"},
         ],
         questions=["Q_DURATION_HOT", "Q_CAN_STAND"],
         recommendation_th=REC_ORANGE,
         reference_citation="Ruys et al. 2012"),
    # O-HEAT-2: exertion + panting
    dict(code="O-HEAT-2", disease="HeatStroke", triage_level="ORANGE", priority=3,
         conditions=[
             {"type": "symptom", "key": "heavy_panting"},
             {"type": "symptom", "key": "recent_exertion"},
         ],
         questions=["Q_DURATION_HOT"],
         recommendation_th=REC_ORANGE,
         reference_citation="MTS exertional heat illness"),
    # O-HEAT-3: panting + drooling + heat
    dict(code="O-HEAT-3", disease="HeatStroke", triage_level="ORANGE", priority=3,
         conditions=[
             {"type": "symptom", "key": "panting"},
             {"type": "symptom", "key": "drooling"},
             {"type": "answer", "key": "Q_DURATION_HOT", "op": "ge", "value": 30},
         ],
         questions=["Q_DURATION_HOT"],
         recommendation_th=REC_ORANGE,
         reference_citation="Bruchim et al. 2017"),

    # Y-HEAT-1  (panting + some heat exposure, but short)
    dict(code="Y-HEAT-1", disease="HeatStroke", triage_level="YELLOW", priority=4,
         conditions=[
             {"type": "symptom", "key": "panting"},
             {"type": "answer", "key": "Q_DURATION_HOT", "op": "gt", "value": 0},
             {"type": "answer", "key": "Q_DURATION_HOT", "op": "lt", "value": 30},
         ],
         questions=["Q_DURATION_HOT"],
         recommendation_th=REC_YELLOW + " ให้พาเข้าที่ร่ม/แอร์ ลองวัดอุณหภูมิทวารหนัก",
         reference_citation=""),
    # Y-HEAT-2: post-exercise panting WITH concerning sign (weakness or lethargy)
    # — plain exercise panting without red flags → GREEN (G-HEAT-2)
    dict(code="Y-HEAT-2", disease="HeatStroke", triage_level="YELLOW", priority=4,
         conditions=[
             {"type": "symptom", "key": "panting"},
             {"type": "symptom", "key": "recent_exertion"},
             {"type": "any_symptom", "keys": ["weakness", "lethargy"]},
         ],
         questions=[],
         recommendation_th=REC_YELLOW + " หอบหลังเล่น + อ่อนแรง อาจเป็น exertional heat illness",
         reference_citation="MTS exertional heat illness"),

    # G-HEAT-1  (หอบ + ไม่ได้อยู่ในที่ร้อน + ต้องรู้ trigger)
    dict(code="G-HEAT-1", disease="HeatStroke", triage_level="GREEN", priority=5,
         conditions=[
             {"type": "symptom", "key": "panting"},
             {"type": "answer", "key": "Q_DURATION_HOT", "op": "eq", "value": 0},
             {"type": "symptom", "key": "high_body_temp", "op": "absent"},
             {"type": "answer", "key": "Q_PANTING_TRIGGER",
              "op": "in", "value": ["exercise", "heat", "excitement"]},
         ],
         questions=["Q_DURATION_HOT", "Q_PANTING_TRIGGER"],
         recommendation_th=REC_GREEN,
         reference_citation=""),
    # G-HEAT-2  (หอบมี trigger ชัดเจน ไม่มีอาการเสี่ยงอื่น)
    dict(code="G-HEAT-2", disease="HeatStroke", triage_level="GREEN", priority=5,
         conditions=[
             {"type": "any_symptom", "keys": ["panting", "recent_exertion"]},
             {"type": "symptom", "key": "weakness", "op": "absent"},
             {"type": "symptom", "key": "high_body_temp", "op": "absent"},
             {"type": "answer", "key": "Q_PANTING_TRIGGER",
              "op": "in", "value": ["exercise", "heat", "excitement"]},
         ],
         questions=["Q_PANTING_TRIGGER"],
         recommendation_th=REC_GREEN,
         reference_citation=""),

    # Y-HEAT-PROLONGED  (หอบ + อยู่ในที่ร้อนนาน ≥30 นาที แต่ยังไม่มีอาการรุนแรงอื่น)
    # — คั่นกลางระหว่าง O-HEAT (ต้องมี high_body_temp) กับ G-HEAT (duration=0)
    #   ไม่ให้ fallback ไป GREEN เมื่อเจ้าของบอกแค่ "หอบ + กลางแดด 1 ชม"
    dict(code="Y-HEAT-PROLONGED", disease="HeatStroke", triage_level="YELLOW", priority=4,
         conditions=[
             {"type": "any_symptom", "keys": ["panting", "heavy_panting"]},
             {"type": "answer", "key": "Q_DURATION_HOT", "op": "ge", "value": 30},
         ],
         questions=["Q_DURATION_HOT"],
         recommendation_th=(REC_YELLOW +
             " อยู่ในที่ร้อนเป็นเวลานาน ควรให้สัตวแพทย์ตรวจประเมินภาวะ "
             "heat exhaustion ก่อนลุกลามเป็น heat stroke"),
         reference_citation="Bruchim et al. 2017"),

    # Y-HEAT-UNKNOWN  (หอบไม่มีสาเหตุชัดเจน / หอบตลอดเวลา — ควรให้สัตวแพทย์ตรวจ)
    dict(code="Y-HEAT-UNKNOWN", disease="HeatStroke", triage_level="YELLOW", priority=4,
         conditions=[
             {"type": "any_symptom", "keys": ["panting", "heavy_panting"]},
             {"type": "answer", "key": "Q_PANTING_TRIGGER",
              "op": "in", "value": ["unknown", "constant"]},
         ],
         questions=["Q_PANTING_TRIGGER"],
         recommendation_th=(REC_YELLOW +
             " การหอบที่ไม่มีสาเหตุชัดเจน หรือหอบตลอดเวลา อาจเป็นสัญญาณของโรคหัวใจ "
             "ปอด หรือระบบทางเดินหายใจ ควรให้สัตวแพทย์ตรวจเช็ค"),
         reference_citation="Cote E. Clinical Veterinary Advisor 2020 — chronic tachypnea"),

    # ==================== PARVOVIRUS ====================
    # R-PARVO-1: bloody_vomit + bloody_diarrhea + puppy + not_vaccinated
    # + confirm with Q_CAN_EAT + Q_LETHARGY_LEVEL (severity markers)
    dict(code="R-PARVO-1", disease="Parvovirus", triage_level="RED", priority=2,
         conditions=[
             {"type": "symptom", "key": "bloody_vomit"},
             {"type": "symptom", "key": "bloody_diarrhea"},
             {"type": "answer", "key": "Q_AGE_MONTHS", "op": "lt", "value": 12},
             {"type": "answer", "key": "Q_VACCINATED", "op": "eq", "value": "no"},
             {"type": "answer", "key": "Q_CAN_EAT", "op": "eq", "value": "no"},
         ],
         questions=["Q_AGE_MONTHS", "Q_VACCINATED", "Q_CAN_EAT"],
         recommendation_th=REC_RED + " สงสัย Canine Parvovirus — โรคติดต่อร้ายแรง! กักแยกจากสุนัขตัวอื่น",
         reference_citation="Decaro & Buonavoglia 2012; AAHA Parvovirus guidelines"),
    # R-PARVO-2: vomit+diarrhea+puppy+not_vaccinated+dehydrated
    dict(code="R-PARVO-2", disease="Parvovirus", triage_level="RED", priority=2,
         conditions=[
             {"type": "symptom", "key": "vomit"},
             {"type": "symptom", "key": "diarrhea"},
             {"type": "symptom", "key": "dehydration"},
             {"type": "answer", "key": "Q_AGE_MONTHS", "op": "lt", "value": 12},
             {"type": "answer", "key": "Q_VACCINATED", "op": "eq", "value": "no"},
         ],
         questions=["Q_AGE_MONTHS", "Q_VACCINATED", "Q_DEHYDRATED"],
         recommendation_th=REC_RED + " สงสัย Parvovirus + ภาวะขาดน้ำ",
         reference_citation="Decaro & Buonavoglia 2012"),
    # R-PARVO-3: bloody_diarrhea + vomit >5x + puppy
    dict(code="R-PARVO-3", disease="Parvovirus", triage_level="RED", priority=2,
         conditions=[
             {"type": "symptom", "key": "bloody_diarrhea"},
             {"type": "answer", "key": "Q_VOMIT_FREQ", "op": "ge", "value": 5}, # op: "ge" = greater or equal (≥)
             {"type": "answer", "key": "Q_AGE_MONTHS", "op": "lt", "value": 12}, # op: "lt" = less than (<)
         ],
         questions=["Q_VOMIT_FREQ", "Q_AGE_MONTHS"],
         recommendation_th=REC_RED,
         reference_citation="AAHA Parvovirus guidelines"),
    # R-PARVO-4: bloody_diarrhea + puppy + not_vaccinated = classic Parvo
    # + confirm with Q_LETHARGY_LEVEL (severe lethargy = red flag)
    dict(code="R-PARVO-4", disease="Parvovirus", triage_level="RED", priority=2,
         conditions=[
             {"type": "symptom", "key": "bloody_diarrhea"},
             {"type": "answer", "key": "Q_AGE_MONTHS", "op": "lt", "value": 12},
             {"type": "answer", "key": "Q_VACCINATED", "op": "eq", "value": "no"},
             {"type": "answer", "key": "Q_LETHARGY_LEVEL", "op": "in", "value": ["mild", "severe"]},
         ],
         questions=["Q_AGE_MONTHS", "Q_VACCINATED", "Q_LETHARGY_LEVEL"],
         recommendation_th=(REC_RED +
             " ท้องเสียเลือดในลูกสุนัขที่ไม่ได้ฉีดวัคซีน = สงสัย Canine Parvovirus "
             "ซึ่งมีอัตราตายสูง ควรกักแยกจากสุนัขตัวอื่นและรีบพาไปทันที"),
         reference_citation="Decaro & Buonavoglia 2012; AAHA Parvovirus guidelines"),

    # O-PARVO-1
    dict(code="O-PARVO-1", disease="Parvovirus", triage_level="ORANGE", priority=3,
         conditions=[
             {"type": "any_symptom", "keys": ["vomit", "bloody_vomit"]},
             {"type": "any_symptom", "keys": ["diarrhea", "bloody_diarrhea"]},
             {"type": "answer", "key": "Q_AGE_MONTHS", "op": "lt", "value": 12},
         ],
         questions=["Q_AGE_MONTHS", "Q_VACCINATED", "Q_BLOOD_IN_STOOL"],
         recommendation_th=REC_ORANGE + " ลูกสุนัขที่มีอาการ GI ควรตรวจเร่งด่วน",
         reference_citation="Ruys et al. 2012"),
    # O-PARVO-2: bloody_vomit + older_dog (not parvo but still red flag)
    dict(code="O-PARVO-2", disease="Parvovirus", triage_level="ORANGE", priority=3,
         conditions=[
             {"type": "symptom", "key": "bloody_vomit"},
             {"type": "answer", "key": "Q_AGE_MONTHS", "op": "ge", "value": 12},
         ],
         questions=["Q_AGE_MONTHS"],
         recommendation_th=REC_ORANGE + " อาการเลือดออกในระบบย่อยอาหารต้องได้รับการตรวจ",
         reference_citation=""),
    # O-PARVO-3: not_vaccinated puppy + vomit (no blood yet)
    dict(code="O-PARVO-3", disease="Parvovirus", triage_level="ORANGE", priority=3,
         conditions=[
             {"type": "symptom", "key": "vomit"},
             {"type": "answer", "key": "Q_AGE_MONTHS", "op": "lt", "value": 12},
             {"type": "answer", "key": "Q_VACCINATED", "op": "eq", "value": "no"},
         ],
         questions=["Q_AGE_MONTHS", "Q_VACCINATED"],
         recommendation_th=REC_ORANGE + " ลูกสุนัขไม่ได้ฉีดวัคซีน + อาเจียน = เสี่ยง Parvo",
         reference_citation=""),
    # R-PARVO-5: อ้วก ≥ 5 ครั้งใน 24 ชม + puppy + not_vacc + ไม่กิน/ซึมมาก
    dict(code="R-PARVO-5", disease="Parvovirus", triage_level="RED", priority=2,
         conditions=[
             {"type": "symptom", "key": "vomit"},
             {"type": "answer", "key": "Q_VOMIT_FREQ", "op": "ge", "value": 5},
             {"type": "answer", "key": "Q_AGE_MONTHS", "op": "lt", "value": 12},
             {"type": "answer", "key": "Q_VACCINATED", "op": "eq", "value": "no"},
             {"type": "answer", "key": "Q_CAN_EAT", "op": "eq", "value": "no"},
         ],
         questions=["Q_VOMIT_FREQ", "Q_AGE_MONTHS", "Q_VACCINATED", "Q_CAN_EAT"],
         recommendation_th=(REC_RED +
             " อ้วกมากกว่า 5 ครั้งในลูกสุนัขที่ไม่ได้ฉีดวัคซีน = สงสัย Parvo "
             "เสี่ยงต่อภาวะขาดน้ำ/hypoglycemia รุนแรง"),
         reference_citation="Decaro & Buonavoglia 2012; Silverstein & Hopper 2015"),
    # O-PARVO-4: adult หรือทุกช่วงอายุ อ้วก ≥ 5 ครั้ง = acute severe gastroenteritis
    dict(code="O-PARVO-4", disease="Parvovirus", triage_level="ORANGE", priority=3,
         conditions=[
             {"type": "symptom", "key": "vomit"},
             {"type": "answer", "key": "Q_VOMIT_FREQ", "op": "ge", "value": 5},
         ],
         questions=["Q_VOMIT_FREQ"],
         recommendation_th=(REC_ORANGE +
             " อ้วกมากกว่า 5 ครั้งใน 24 ชม = acute severe gastroenteritis "
             "เสี่ยงต่อ dehydration + electrolyte imbalance"),
         reference_citation="Silverstein & Hopper 2015 (Small Animal Critical Care)"),

    # Y-PARVO-1: adult vomit+diarrhea (no blood)
    dict(code="Y-PARVO-1", disease="Parvovirus", triage_level="YELLOW", priority=4,
         conditions=[
             {"type": "symptom", "key": "vomit"},
             {"type": "symptom", "key": "diarrhea"},
             {"type": "answer", "key": "Q_AGE_MONTHS", "op": "ge", "value": 12},
             {"type": "symptom", "key": "bloody_vomit", "op": "absent"},
             {"type": "symptom", "key": "bloody_diarrhea", "op": "absent"},
         ],
         questions=["Q_AGE_MONTHS"],
         recommendation_th=REC_YELLOW + " สังเกตอาการ 12–24 ชม. ให้น้ำเกลือแร่",
         reference_citation=""),
    # Y-PARVO-2: puppy diarrhea only, still eating (puppy context required)
    dict(code="Y-PARVO-2", disease="Parvovirus", triage_level="YELLOW", priority=4,
         conditions=[
             {"type": "symptom", "key": "diarrhea"},
             {"type": "symptom", "key": "puppy"},
             {"type": "answer", "key": "Q_CAN_EAT", "op": "eq", "value": "yes"},
             {"type": "symptom", "key": "bloody_diarrhea", "op": "absent"},
         ],
         questions=["Q_CAN_EAT"],
         recommendation_th=REC_YELLOW,
         reference_citation=""),
    # Y-PARVO-3: อ้วก 2–4 ครั้ง = moderate vomiting, warrants vet attention
    dict(code="Y-PARVO-3", disease="Parvovirus", triage_level="YELLOW", priority=4,
         conditions=[
             {"type": "symptom", "key": "vomit"},
             {"type": "answer", "key": "Q_VOMIT_FREQ", "op": "ge", "value": 2},
             {"type": "answer", "key": "Q_VOMIT_FREQ", "op": "lt", "value": 5},
             {"type": "symptom", "key": "bloody_vomit", "op": "absent"},
         ],
         questions=["Q_VOMIT_FREQ"],
         recommendation_th=REC_YELLOW + " อ้วก 2-4 ครั้ง ควรให้พักท้อง 6-8 ชม + ให้น้ำเกลือแร่",
         reference_citation=""),

    # G-PARVO-1
    dict(code="G-PARVO-1", disease="Parvovirus", triage_level="GREEN", priority=5,
         conditions=[
             {"type": "symptom", "key": "vomit"},
             {"type": "answer", "key": "Q_VOMIT_FREQ", "op": "le", "value": 1},
             {"type": "answer", "key": "Q_CAN_EAT", "op": "eq", "value": "yes"},
             {"type": "symptom", "key": "bloody_vomit", "op": "absent"},
         ],
         questions=["Q_VOMIT_FREQ", "Q_CAN_EAT"],
         recommendation_th=REC_GREEN + " อาเจียนครั้งเดียวในสุนัขที่กินได้ปกติ มักไม่น่ากังวล",
         reference_citation=""),
    # G-PARVO-2
    dict(code="G-PARVO-2", disease="Parvovirus", triage_level="GREEN", priority=5,
         conditions=[
             {"type": "symptom", "key": "diarrhea"},
             {"type": "answer", "key": "Q_CAN_EAT", "op": "eq", "value": "yes"},
             {"type": "symptom", "key": "lethargy", "op": "absent"},
         ],
         questions=["Q_CAN_EAT"],
         recommendation_th=REC_GREEN,
         reference_citation=""),

    # ==================== TICK-BORNE ====================
    # R-TICK-1: tick + nosebleed + pale_gums
    dict(code="R-TICK-1", disease="TickBorne", triage_level="RED", priority=2,
         conditions=[
             {"type": "symptom", "key": "tick_infestation"},
             {"type": "symptom", "key": "nosebleed"},
             {"type": "answer", "key": "Q_GUM_COLOR", "op": "eq", "value": "pale"},
         ],
         questions=["Q_TICK_PRESENT", "Q_GUM_COLOR", "Q_NOSEBLEED"],
         recommendation_th=REC_RED + " สงสัย Ehrlichiosis / Thrombocytopenia — ภาวะเลือดออกจากเกล็ดเลือดต่ำ",
         reference_citation="Harrus & Waner 2011 (Ehrlichia canis)"),
    # R-TICK-2: dark_urine + yellow_gums (Babesia)
    dict(code="R-TICK-2", disease="TickBorne", triage_level="RED", priority=2,
         conditions=[
             {"type": "symptom", "key": "dark_urine"},
             {"type": "answer", "key": "Q_GUM_COLOR", "op": "in", "value": ["pale", "yellow"]},
         ],
         questions=["Q_DARK_URINE", "Q_GUM_COLOR"],
         recommendation_th=REC_RED + " สงสัย Babesiosis — ภาวะโลหิตจางเม็ดเลือดแดงแตก",
         reference_citation="Köster et al. 2015 (Canine Babesiosis)"),

    # O-TICK-1: tick exposure + pale_gums (any amount, now or recently)
    # REQUIRES at least one tick-related symptom to anchor this rule
    dict(code="O-TICK-1", disease="TickBorne", triage_level="ORANGE", priority=3,
         conditions=[
             {"type": "any_symptom", "keys": ["tick_infestation", "pale_gums", "nosebleed", "lethargy"]},
             {"type": "answer", "key": "Q_TICK_PRESENT", "op": "in", "value": ["many", "past", "few"]},
             {"type": "answer", "key": "Q_GUM_COLOR", "op": "eq", "value": "pale"},
         ],
         questions=["Q_TICK_PRESENT", "Q_GUM_COLOR"],
         recommendation_th=REC_ORANGE + " เห็บ + เหงือกซีด = เสี่ยง tick-borne disease",
         reference_citation="Harrus & Waner 2011"),
    # O-TICK-2: tick + nosebleed (gums normal)
    dict(code="O-TICK-2", disease="TickBorne", triage_level="ORANGE", priority=3,
         conditions=[
             {"type": "symptom", "key": "tick_infestation"},
             {"type": "symptom", "key": "nosebleed"},
         ],
         questions=["Q_TICK_PRESENT", "Q_NOSEBLEED"],
         recommendation_th=REC_ORANGE,
         reference_citation=""),
    # O-TICK-3: tick + petechiae
    dict(code="O-TICK-3", disease="TickBorne", triage_level="ORANGE", priority=3,
         conditions=[
             {"type": "symptom", "key": "petechiae"},
             {"type": "any_symptom", "keys": ["tick_infestation"]},
         ],
         questions=["Q_TICK_PRESENT"],
         recommendation_th=REC_ORANGE,
         reference_citation=""),

    # Y-TICK-1: tick + lethargy (gums ok)
    dict(code="Y-TICK-1", disease="TickBorne", triage_level="YELLOW", priority=4,
         conditions=[
             {"type": "symptom", "key": "tick_infestation"},
             {"type": "symptom", "key": "lethargy"},
             {"type": "answer", "key": "Q_GUM_COLOR", "op": "eq", "value": "pink"},
         ],
         questions=["Q_GUM_COLOR", "Q_TICK_PRESENT"],
         recommendation_th=REC_YELLOW + " ควรตรวจเลือด CBC ภายใน 1–2 วัน",
         reference_citation=""),
    # Y-TICK-2: few ticks + mild symptom (lethargy)
    dict(code="Y-TICK-2", disease="TickBorne", triage_level="YELLOW", priority=4,
         conditions=[
             {"type": "symptom", "key": "tick_infestation"},
             {"type": "answer", "key": "Q_TICK_PRESENT", "op": "eq", "value": "few"},
             {"type": "symptom", "key": "lethargy"},
             {"type": "symptom", "key": "nosebleed", "op": "absent"},
         ],
         questions=["Q_TICK_PRESENT"],
         recommendation_th=REC_YELLOW + " เอาเห็บออก + ใช้ยาฆ่าเห็บ สังเกตอาการ 1–2 สัปดาห์",
         reference_citation=""),
    # Y-TICK-3: past ticks + mild lethargy
    dict(code="Y-TICK-3", disease="TickBorne", triage_level="YELLOW", priority=4,
         conditions=[
             {"type": "answer", "key": "Q_TICK_PRESENT", "op": "eq", "value": "past"},
             {"type": "symptom", "key": "lethargy"},
         ],
         questions=["Q_TICK_PRESENT"],
         recommendation_th=REC_YELLOW,
         reference_citation=""),

    # G-TICK-1
    dict(code="G-TICK-1", disease="TickBorne", triage_level="GREEN", priority=5,
         conditions=[
             {"type": "symptom", "key": "tick_infestation"},
             {"type": "answer", "key": "Q_TICK_PRESENT", "op": "eq", "value": "few"},
             {"type": "symptom", "key": "lethargy", "op": "absent"},
             {"type": "answer", "key": "Q_GUM_COLOR", "op": "eq", "value": "pink"},
         ],
         questions=["Q_TICK_PRESENT", "Q_GUM_COLOR"],
         recommendation_th=REC_GREEN + " เอาเห็บออก + กันเห็บทุกเดือน",
         reference_citation=""),
    # G-TICK-2: tick present (few/past) + dog on prevention + no concerning symptoms
    # NOTE: require tick_infestation symptom so this rule only matches when
    #       user ACTUALLY talks about ticks (not as a generic GREEN fallback).
    dict(code="G-TICK-2", disease="TickBorne", triage_level="GREEN", priority=5,
         conditions=[
             {"type": "symptom", "key": "tick_infestation"},
             {"type": "answer", "key": "Q_TICK_PRESENT", "op": "in", "value": ["few", "past", "none"]},
             {"type": "symptom", "key": "lethargy", "op": "absent"},
             {"type": "symptom", "key": "pale_gums", "op": "absent"},
         ],
         questions=["Q_TICK_PRESENT"],
         recommendation_th=REC_GREEN,
         reference_citation=""),

    # G-TICK-3: scratching only (flea/tick dermatitis — common in Thai climate)
    dict(code="G-TICK-3", disease="TickBorne", triage_level="GREEN", priority=5,
         conditions=[
             {"type": "symptom", "key": "scratching"},
             {"type": "symptom", "key": "lethargy", "op": "absent"},
             {"type": "symptom", "key": "pale_gums", "op": "absent"},
             {"type": "symptom", "key": "nosebleed", "op": "absent"},
         ],
         questions=[],
         recommendation_th=(REC_GREEN +
             " สงสัย flea/tick dermatitis — ใช้ยาป้องกันเห็บหมัดทุกเดือน "
             "อาบน้ำสม่ำเสมอ ถ้ายังเกาคันไม่หายใน 2 สัปดาห์ให้ปรึกษาสัตวแพทย์"),
         reference_citation="Dryden 2009 (Flea dermatitis in dogs)"),

    # Y-TICK-4: scratching + lethargy = systemic sign, possibly severe infestation
    dict(code="Y-TICK-4", disease="TickBorne", triage_level="YELLOW", priority=4,
         conditions=[
             {"type": "symptom", "key": "scratching"},
             {"type": "symptom", "key": "lethargy"},
         ],
         questions=[],
         recommendation_th=REC_YELLOW + " เกาคัน + ซึม อาจเป็นปฏิกิริยาจากเห็บหมัดรุนแรง",
         reference_citation=""),

         # ==================== CONSTIPATION ====================
# Y-GI-CONSTIP: ท้องผูก 1-3 วัน (ยังไม่เร่งด่วนมาก)
dict(code="Y-GI-CONSTIP", disease="Constipation", triage_level="YELLOW", priority=4,
     conditions=[
         {"type": "symptom", "key": "constipation"},
         {"type": "answer", "key": "Q_CONSTIPATION_DAYS", "op": "lt", "value": 5},
     ],
     questions=["Q_CONSTIPATION_DAYS"],
     recommendation_th=REC_YELLOW + " เพิ่มน้ำดื่ม + อาหารเส้นใย ถ้าเกิน 3 วันให้พบสัตวแพทย์",
     reference_citation="Washabau 2001 (Canine constipation)"),

# R-GI-CONSTIP: ท้องผูก >3 วัน + อ้วก = megacolon risk
dict(code="R-GI-CONSTIP", disease="Constipation", triage_level="RED", priority=2,
     conditions=[
         {"type": "symptom", "key": "constipation"},
         {"type": "any_symptom", "keys": ["vomit", "lethargy"]},
         {"type": "answer", "key": "Q_CONSTIPATION_DAYS", "op": "ge", "value": 5},
     ],
     questions=["Q_CONSTIPATION_DAYS"],
     recommendation_th=REC_RED + " ท้องผูกเกิน 3 วัน + อ้วก/ซึม = เสี่ยง megacolon/obstruction",
     reference_citation="Washabau 2001; Silverstein & Hopper 2015"),
]
