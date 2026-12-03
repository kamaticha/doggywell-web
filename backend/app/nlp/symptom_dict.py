"""
Thai Symptom Dictionary
=======================
Maps Thai colloquial / medical surface forms → canonical symptom IDs.
This is the raw dictionary; the DB table `symptom_terms` is seeded from this.

Categories: gi, respiratory, neuro, skin, tick, general, env
"""

DEFAULT_SYMPTOMS = [
    # ========== GI (gastrointestinal) ==========
    dict(canonical="vomit",            category="gi", severity_weight=2,
         thai_terms=["อาเจียน", "อ้วก", "แหวะ", "สำรอก", "ขย้อน", "คลื่นไส้"]),
    dict(canonical="bloody_vomit",     category="gi", severity_weight=3,
         thai_terms=["อาเจียนเลือด", "อ้วกเลือด", "แหวะเลือด", "อ้วกมีเลือด", "อาเจียนมีเลือดปน"]),
    dict(canonical="diarrhea",         category="gi", severity_weight=2,
         thai_terms=["ท้องเสีย", "ท้องร่วง", "ขี้เหลว", "ขี้แหลก", "ถ่ายเหลว", "ลงท้อง"]),
    dict(canonical="bloody_diarrhea",  category="gi", severity_weight=3,
         thai_terms=["ท้องเสียเลือด", "ขี้เลือด", "ถ่ายเลือด", "อุจจาระมีเลือด", "ถ่ายมีเลือดปน", "ขี้แหลกเลือด"]),
    dict(canonical="loss_of_appetite", category="gi", severity_weight=2,
         thai_terms=["ไม่กินข้าว", "ไม่กิน", "เบื่ออาหาร", "กินน้อยลง", "ไม่สนใจอาหาร"]),
    dict(canonical="dehydration",      category="gi", severity_weight=3,
         thai_terms=["ขาดน้ำ", "ปากแห้ง", "เหงือกแห้ง", "ตาโหล", "ผิวหนังเด้งช้า"]),

    # ========== Respiratory ==========
    dict(canonical="panting",          category="respiratory", severity_weight=1,
         thai_terms=["หอบ", "หายใจหอบ", "ลิ้นห้อย", "หายใจเร็ว"]),
    dict(canonical="heavy_panting",    category="respiratory", severity_weight=3,
         thai_terms=["หอบหนัก", "หอบมาก", "หอบรุนแรง", "หายใจหอบมาก", "ลิ้นม่วง"]),
    dict(canonical="difficulty_breathing", category="respiratory", severity_weight=3,
         thai_terms=["หายใจไม่ออก", "หายใจลำบาก", "หายใจติดขัด", "หอบจนตัวโยน"]),
    dict(canonical="drooling",         category="respiratory", severity_weight=1,
         thai_terms=["น้ำลายไหล", "น้ำลายฟูม", "น้ำลายเหนียว"]),

    # ========== Neuro / General ==========
    dict(canonical="seizure",          category="neuro", severity_weight=3,
         thai_terms=["ชัก", "ชักเกร็ง", "กระตุก", "เกร็งทั้งตัว", "ชักกระตุก"]),
    dict(canonical="unconscious",      category="neuro", severity_weight=3,
         thai_terms=["หมดสติ", "สลบ", "ไม่รู้สึกตัว", "ลืมตาไม่ขึ้น", "เรียกไม่ตอบ"]),
    dict(canonical="lethargy",         category="general", severity_weight=2,
         thai_terms=["ซึม", "เซื่อง", "ไม่มีแรง", "อ่อนเพลีย", "นอนทั้งวัน", "ไม่เล่น", "ซึมมาก"]),
    dict(canonical="high_body_temp",   category="general", severity_weight=3,
         thai_terms=["ตัวร้อน", "ตัวร้อนจัด", "มีไข้", "ตัวร้อนผิดปกติ"]),
    dict(canonical="weakness",         category="general", severity_weight=2,
         thai_terms=["อ่อนแรง", "ยืนไม่ไหว", "เดินโซเซ", "ล้มตัวลง", "เดินไม่ไหว"]),
    dict(canonical="pale_gums",        category="general", severity_weight=3,
         thai_terms=["เหงือกซีด", "เหงือกขาว", "เหงือกจาง", "ลิ้นซีด"]),
    dict(canonical="yellow_gums",      category="general", severity_weight=3,
         thai_terms=["เหงือกเหลือง", "ตัวเหลือง", "ตาเหลือง", "ดีซ่าน"]),

    # ========== Tick / Blood-borne ==========
    dict(canonical="tick_infestation", category="tick", severity_weight=2,
         thai_terms=["เห็บ", "เห็บเต็มตัว", "เห็บเยอะ", "มีเห็บ", "เห็บติด"]),
    dict(canonical="scratching",       category="tick", severity_weight=1,
         thai_terms=["เกา", "คัน", "เกาตัว", "เกาเยอะ", "คันเยอะ", "คันมาก",
                     "เกาหู", "เกาคัน", "คันตัว", "คันทั้งตัว"]),
    dict(canonical="nosebleed",        category="tick", severity_weight=3,
         thai_terms=["เลือดกำเดา", "เลือดกำเดาไหล", "เลือดออกจมูก", "จมูกเลือดไหล"]),
    dict(canonical="dark_urine",       category="tick", severity_weight=3,
         thai_terms=["ปัสสาวะสีน้ำโค้ก", "ฉี่สีน้ำโค้ก", "ฉี่สีโค้ก", "ปัสสาวะสีโค้ก",
                     "ฉี่สีเข้ม", "ฉี่สีน้ำตาล", "ฉี่สีน้ำตาลเข้ม", "ฉี่สีแดง", "ฉี่สีดำ",
                     "ปัสสาวะมีเลือด", "ฉี่มีเลือด", "ฉี่เป็นเลือด"]),
    dict(canonical="petechiae",        category="tick", severity_weight=3,
         thai_terms=["จุดจ้ำเลือด", "จ้ำเลือดใต้ผิว", "ผื่นแดงเล็กๆ", "จุดเลือดใต้ผิวหนัง"]),

    # ========== Env context (heat trigger) ==========
    dict(canonical="hot_environment",  category="env", severity_weight=2,
         thai_terms=["อยู่กลางแดด", "อยู่ในรถ", "ตากแดด", "อากาศร้อน", "กลางแดดจัด", "ติดอยู่ในรถ"]),
    dict(canonical="recent_exertion",  category="env", severity_weight=1,
         thai_terms=["วิ่งเล่น", "เพิ่งเล่น", "ออกกำลัง", "วิ่งมาเหนื่อย"]),

    # ========== Age / Context clues ==========
    dict(canonical="puppy",            category="general", severity_weight=2,
         thai_terms=["ลูกหมา", "ลูกสุนัข", "ลูกหมาเล็ก", "เด็ก", "ตัวเล็ก"]),
    dict(canonical="not_vaccinated",   category="general", severity_weight=2,
         thai_terms=["ไม่ได้ฉีดวัคซีน", "ไม่ฉีดวัคซีน", "ยังไม่ฉีด", "ไม่ได้ฉีด"]),


# ========== GI (gastrointestinal) ==========
     dict(canonical="constipation",     category="gi", severity_weight=2,
          thai_terms=["ท้องผูก", "ขี้ไม่ออก", "ถ่ายไม่ออก", "เบ่งขี้ไม่ออก", 
                 "หลายวันไม่ถ่าย", "อึไม่ออก", "ขี้แห้งแข็ง"]),
]


# Flat reverse index for quick keyword match
THAI_SYMPTOM_DICT: dict[str, str] = {}
for item in DEFAULT_SYMPTOMS:
    for term in item["thai_terms"]:
        THAI_SYMPTOM_DICT[term] = item["canonical"]
