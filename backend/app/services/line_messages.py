"""Build LINE Flex / Quick Reply messages from DialogueStep output."""
from __future__ import annotations
from linebot.v3.messaging import (
    TextMessage,
    QuickReply,
    QuickReplyItem,
    MessageAction,
    PostbackAction,
    FlexMessage,
    FlexContainer,
)
import json

from ..nlp.symptom_dict import DEFAULT_SYMPTOMS


TRIAGE_META = {
    "RED":     {"color": "#E53935", "emoji": "🔴", "label": "ฉุกเฉิน"},
    "ORANGE":  {"color": "#FB8C00", "emoji": "🟠", "label": "เร่งด่วน"},
    "YELLOW":  {"color": "#FDD835", "emoji": "🟡", "label": "ควรไปพบ"},
    "GREEN":   {"color": "#43A047", "emoji": "🟢", "label": "ไม่เร่งด่วน"},
    "UNKNOWN": {"color": "#757575", "emoji": "⚪", "label": "ไม่สามารถประเมินได้"},
}


# Map canonical symptom code → Thai display label (ใช้คำแรกใน thai_terms)
SYMPTOM_TH = {s["canonical"]: s["thai_terms"][0] for s in DEFAULT_SYMPTOMS if s["thai_terms"]}


DISEASE_TH = {
    "HeatStroke": "ฮีตสโตรก (Heat Stroke)",
    "Parvovirus": "ไวรัสพาร์โว (Parvovirus)",
    "TickBorne":  "โรคจากเห็บ (Tick-borne)",
    "CRITICAL":   "อาการวิกฤต",
    "Unknown":    "ไม่สามารถระบุได้ชัดเจน",
}


def _th_symptom(code: str) -> str:
    return SYMPTOM_TH.get(code, code)


def _th_disease(code: str) -> str:
    return DISEASE_TH.get(code, code or "-")


def build_vet_carousel(vets: list, limit: int = 10) -> FlexMessage:
    """Flex carousel of vet clinics with Google Maps buttons."""
    bubbles = []
    for v in vets[:limit]:
        maps_url = (
            f"https://www.google.com/maps/dir/?api=1&destination={v.latitude},{v.longitude}"
            if v.latitude and v.longitude
            else f"https://www.google.com/maps/search/?api=1&query={v.name}"
        )
        chips = []
        if v.is_24h:            chips.append({"type": "text", "text": "⏰ 24 ชม.", "size": "xs", "color": "#DC2626", "flex": 0})
        if v.accepts_emergency: chips.append({"type": "text", "text": "🚨 ฉุกเฉิน", "size": "xs", "color": "#D97706", "flex": 0})

        buttons = [{
            "type": "button", "style": "primary", "color": "#FF8C42", "height": "sm",
            "action": {"type": "uri", "label": "🗺 เปิดใน Maps", "uri": maps_url},
        }]
        if v.phone:
            buttons.append({
                "type": "button", "style": "secondary", "height": "sm",
                "action": {"type": "uri", "label": f"📞 โทร {v.phone}", "uri": f"tel:{v.phone}"},
            })

        bubbles.append({
            "type": "bubble", "size": "kilo",
            "body": {
                "type": "box", "layout": "vertical", "spacing": "sm",
                "contents": [
                    {"type": "text", "text": v.name, "weight": "bold", "size": "md", "wrap": True},
                    {"type": "box", "layout": "horizontal", "spacing": "sm", "contents": chips} if chips
                        else {"type": "spacer", "size": "xs"},
                    {"type": "text", "wrap": True, "size": "xs", "color": "#525252",
                     "text": f"{v.address or ''}  {v.district or ''}  {v.province or ''}".strip()},
                ],
            },
            "footer": {
                "type": "box", "layout": "vertical", "spacing": "xs",
                "contents": buttons,
            },
        })
    return FlexMessage(
        alt_text="คลินิกสัตว์ใกล้ฉัน",
        contents=FlexContainer.from_json(json.dumps({"type": "carousel", "contents": bubbles})),
    )


def build_kb_carousel() -> FlexMessage:
    """Flex carousel of clinical knowledge articles (static content)."""
    articles = [
        ("🤮", "ไวรัสพาร์โว", "Parvovirus — ท้องเสียเลือดในลูกหมา", "#EF4444"),
        ("🌡️", "ฮีตสโตรก", "Heat Stroke — หอบหนักในอากาศร้อน", "#EF4444"),
        ("🕷️", "โรคจากเห็บ", "Ehrlichia / Babesia — เห็บ+เหงือกซีด", "#F59E0B"),
        ("💉", "ตารางวัคซีน", "โปรแกรมวัคซีนสำหรับลูกสุนัข", "#10B981"),
        ("⚠️", "สัญญาณที่ต้องไป รพ.ทันที", "Red flags: ชัก หมดสติ หายใจไม่ออก", "#EF4444"),
    ]
    bubbles = []
    for emoji, title, desc, color in articles:
        bubbles.append({
            "type": "bubble", "size": "kilo",
            "header": {
                "type": "box", "layout": "vertical", "paddingAll": "16px",
                "backgroundColor": color,
                "contents": [
                    {"type": "text", "text": emoji, "size": "3xl", "align": "center", "color": "#ffffff"},
                ],
            },
            "body": {
                "type": "box", "layout": "vertical", "spacing": "sm",
                "contents": [
                    {"type": "text", "text": title, "weight": "bold", "size": "md"},
                    {"type": "text", "text": desc, "size": "xs", "color": "#525252", "wrap": True},
                ],
            },
        })
    return FlexMessage(
        alt_text="คลังความรู้โรคสุนัข",
        contents=FlexContainer.from_json(json.dumps({"type": "carousel", "contents": bubbles})),
    )


def build_dog_list_flex(dogs: list, liff_profile_url: str) -> FlexMessage:
    """Flex carousel of dog profiles + button to open LIFF for editing."""
    bubbles = []
    for d in dogs:
        age = "ไม่ระบุอายุ"
        if d.age_months is not None:
            if d.age_months < 12:
                age = f"{d.age_months} เดือน"
            else:
                y, m = divmod(d.age_months, 12)
                age = f"{y} ปี" + (f" {m} เดือน" if m else "")

        chips_text = []
        if d.is_vaccinated:       chips_text.append("✓ วัคซีน")
        else:                     chips_text.append("✗ ยังไม่ฉีด")
        if d.is_brachycephalic:   chips_text.append("หน้าสั้น")
        if d.is_pregnant:         chips_text.append("ตั้งท้อง")

        bubbles.append({
            "type": "bubble", "size": "kilo",
            "body": {
                "type": "box", "layout": "vertical", "spacing": "sm",
                "contents": [
                    {"type": "text", "text": f"🐕 {d.name}", "weight": "bold", "size": "lg"},
                    {"type": "text", "text": f"{d.breed or 'ไม่ระบุพันธุ์'} · {age}", "size": "xs", "color": "#525252"},
                    {"type": "text", "text": "  ·  ".join(chips_text), "size": "xs", "color": "#FF8C42", "wrap": True, "margin": "sm"},
                ],
            },
        })

    # Add an "edit" bubble at the end
    bubbles.append({
        "type": "bubble", "size": "kilo",
        "body": {
            "type": "box", "layout": "vertical", "spacing": "md", "justifyContent": "center",
            "contents": [
                {"type": "text", "text": "✏️", "size": "4xl", "align": "center"},
                {"type": "text", "text": "แก้ไขข้อมูล", "weight": "bold", "size": "sm", "align": "center"},
                {"type": "text", "text": "เพิ่ม / แก้ / ลบน้องหมา", "size": "xs", "color": "#A3A3A3", "align": "center", "wrap": True},
            ],
        },
        "footer": {
            "type": "box", "layout": "vertical",
            "contents": [{
                "type": "button", "style": "primary", "color": "#FF8C42", "height": "sm",
                "action": {"type": "uri", "label": "เปิดแก้ไข", "uri": liff_profile_url},
            }],
        },
    })

    return FlexMessage(
        alt_text="ข้อมูลน้องหมา",
        contents=FlexContainer.from_json(json.dumps({"type": "carousel", "contents": bubbles})),
    )


def build_history_carousel(assessments: list, dog_map: dict) -> FlexMessage:
    """Flex carousel of past assessments for a specific dog."""
    if not assessments:
        return TextMessage(text="น้องตัวนี้ยังไม่มีประวัติการประเมินเลย 🐾")

    bubbles = []
    for a in assessments[:10]:
        meta = TRIAGE_META.get(a.triage_level, TRIAGE_META["UNKNOWN"])
        when = a.created_at.strftime("%d/%m/%y %H:%M")
        bubbles.append({
            "type": "bubble", "size": "kilo",
            "header": {
                "type": "box", "layout": "vertical",
                "backgroundColor": meta["color"], "paddingAll": "12px",
                "contents": [
                    {"type": "text", "text": f"{meta['emoji']} {meta['label']}",
                     "color": "#ffffff", "weight": "bold", "size": "sm"},
                ],
            },
            "body": {
                "type": "box", "layout": "vertical", "spacing": "sm",
                "contents": [
                    {"type": "text", "text": _th_disease(a.suspected_disease), "weight": "bold", "size": "md"},
                    {"type": "text", "text": f"🕒 {when}", "size": "xs", "color": "#A3A3A3"},
                    {"type": "separator", "margin": "sm"},
                    {"type": "text", "text": ", ".join(_th_symptom(s) for s in (a.extracted_symptoms or [])[:4]) or "-",
                     "size": "xs", "color": "#525252", "wrap": True},
                    {"type": "text", "text": (a.recommendation or "")[:80] + ("..." if len(a.recommendation or "") > 80 else ""),
                     "size": "xs", "color": "#525252", "wrap": True, "margin": "sm"},
                ],
            },
        })
    return FlexMessage(
        alt_text="ประวัติการประเมิน",
        contents=FlexContainer.from_json(json.dumps({"type": "carousel", "contents": bubbles})),
    )


def build_liff_link_flex(title: str, desc: str, liff_url: str, color: str = "#00B900") -> FlexMessage:
    """Flex card with a big button that opens a LIFF URL.
    (Used when Rich Menu URI action can't open LIFF directly — reply with this
    card so user can tap the button to open the LIFF reliably.)"""
    bubble = {
        "type": "bubble",
        "size": "kilo",
        "body": {
            "type": "box", "layout": "vertical", "spacing": "md",
            "contents": [
                {"type": "text", "text": title, "weight": "bold", "size": "lg", "wrap": True},
                {"type": "text", "text": desc, "size": "sm", "color": "#666666", "wrap": True, "margin": "sm"},
            ],
        },
        "footer": {
            "type": "box", "layout": "vertical",
            "contents": [
                {"type": "button", "style": "primary", "color": color, "height": "md",
                 "action": {"type": "uri", "label": "▶ เปิดหน้านี้", "uri": liff_url}},
            ],
        },
    }
    return FlexMessage(
        alt_text=title,
        contents=FlexContainer.from_json(json.dumps(bubble)),
    )


def build_quick_reply_message(step) -> TextMessage:
    """Build a question + Quick Reply buttons.

    Each PostbackAction uses `display_text` to echo the user's choice in chat
    (so there's a visible record of what they tapped).
    """
    items = []
    for choice in step.quick_reply or []:
        payload = json.dumps({
            "action": "answer",
            "question_code": choice["question_code"],
            "value": choice["value"],
        }, ensure_ascii=False)
        label = str(choice["label"])[:20]
        items.append(
            QuickReplyItem(action=PostbackAction(
                label=label,
                data=payload,
                display_text=choice["label"],   # ← echo to chat
            ))
        )
    return TextMessage(text=step.text, quick_reply=QuickReply(items=items))


def build_triage_flex(step) -> FlexMessage:
    """Build a Flex 'result' card based on triage level.

    UNKNOWN level = ระบบระบุโรคไม่ได้ → ใช้สีเทา + แนะนำพบสัตวแพทย์โดยตรง
    """
    d = step.data or {}
    level = d.get("triage_level", "UNKNOWN")
    meta = TRIAGE_META.get(level, TRIAGE_META["UNKNOWN"])
    raw_syms = d.get("symptoms", []) or []
    symptoms_th = ", ".join(_th_symptom(s) for s in raw_syms) if raw_syms else "-"
    recommendation = d.get("recommendation", "")
    disease = _th_disease(d.get("disease", ""))
    rule_code = d.get("rule_code", "")

    is_unknown = level == "UNKNOWN"
    # Header subtitle: UNKNOWN → ไม่แสดง "สงสัย" เพราะยังไม่รู้
    header_subtitle = (
        "แนะนำปรึกษาสัตวแพทย์เพื่อตรวจโดยตรง"
        if is_unknown
        else f"สงสัย: {disease or '-'}"
    )
    # Body section label
    disease_section_label = "สถานะ" if is_unknown else "อาการที่ตรวจพบ"
    disease_section_text = (
        "ระบบยังไม่สามารถระบุโรคที่เกี่ยวข้องได้จากข้อมูลที่ให้มา"
        if is_unknown
        else symptoms_th
    )
    # Primary button: UNKNOWN → พบสัตวแพทย์ / อื่น ๆ → ค้นหาคลินิก
    primary_button_label = (
        "🏥 พบสัตวแพทย์โดยตรง" if is_unknown else "🏥 ค้นหาคลินิกใกล้ฉัน"
    )

    bubble = {
        "type": "bubble",
        "size": "mega",
        "header": {
            "type": "box", "layout": "vertical",
            "backgroundColor": meta["color"], "paddingAll": "20px",
            "contents": [
                {"type": "text", "text": f"{meta['emoji']} ผลประเมิน: {meta['label']}",
                 "color": "#ffffff", "weight": "bold", "size": "lg"},
                {"type": "text", "text": header_subtitle,
                 "color": "#ffffff", "size": "sm", "margin": "sm", "wrap": True},
            ],
        },
        "body": {
            "type": "box", "layout": "vertical", "spacing": "md",
            "contents": [
                {"type": "text", "text": disease_section_label, "weight": "bold", "size": "sm", "color": "#666666"},
                {"type": "text", "text": disease_section_text, "wrap": True, "size": "sm"},
                {"type": "separator", "margin": "md"},
                {"type": "text", "text": "คำแนะนำ", "weight": "bold", "size": "sm", "color": "#666666", "margin": "md"},
                {"type": "text", "text": recommendation, "wrap": True, "size": "sm"},
                {"type": "text", "text": f"Rule: {rule_code}" if rule_code else "Rule: -",
                 "size": "xxs", "color": "#aaaaaa", "margin": "md"},
            ],
        },
        "footer": {
            "type": "box", "layout": "vertical", "spacing": "sm",
            "contents": [
                {"type": "button", "style": "primary", "color": meta["color"],
                 "action": {"type": "uri", "label": primary_button_label,
                            "uri": "https://doggywell-web-2.onrender.com/liff/findvet/"}},
                {"type": "button", "style": "secondary",
                 "action": {"type": "postback", "label": "🔄 ประเมินใหม่",
                            "data": json.dumps({"action": "restart"})}},
            ],
        },
    }
    return FlexMessage(
        alt_text=f"ผลประเมิน: {meta['label']}",
        contents=FlexContainer.from_json(json.dumps(bubble)),
    )
