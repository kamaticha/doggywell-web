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
    "RED":    {"color": "#E53935", "emoji": "🔴", "label": "ฉุกเฉิน"},
    "ORANGE": {"color": "#FB8C00", "emoji": "🟠", "label": "เร่งด่วน"},
    "YELLOW": {"color": "#FDD835", "emoji": "🟡", "label": "ควรไปพบ"},
    "GREEN":  {"color": "#43A047", "emoji": "🟢", "label": "ไม่เร่งด่วน"},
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
    """Build a Flex 'result' card based on triage level."""
    d = step.data or {}
    level = d.get("triage_level", "GREEN")
    meta = TRIAGE_META[level]
    raw_syms = d.get("symptoms", []) or []
    symptoms_th = ", ".join(_th_symptom(s) for s in raw_syms) if raw_syms else "-"
    recommendation = d.get("recommendation", "")
    disease = _th_disease(d.get("disease", ""))
    rule_code = d.get("rule_code", "")

    bubble = {
        "type": "bubble",
        "size": "mega",
        "header": {
            "type": "box", "layout": "vertical",
            "backgroundColor": meta["color"], "paddingAll": "20px",
            "contents": [
                {"type": "text", "text": f"{meta['emoji']} ผลประเมิน: {meta['label']}",
                 "color": "#ffffff", "weight": "bold", "size": "lg"},
                {"type": "text", "text": f"สงสัย: {disease or '-'}",
                 "color": "#ffffff", "size": "sm", "margin": "sm"},
            ],
        },
        "body": {
            "type": "box", "layout": "vertical", "spacing": "md",
            "contents": [
                {"type": "text", "text": "อาการที่ตรวจพบ", "weight": "bold", "size": "sm", "color": "#666666"},
                {"type": "text", "text": symptoms_th, "wrap": True, "size": "sm"},
                {"type": "separator", "margin": "md"},
                {"type": "text", "text": "คำแนะนำ", "weight": "bold", "size": "sm", "color": "#666666", "margin": "md"},
                {"type": "text", "text": recommendation, "wrap": True, "size": "sm"},
                {"type": "text", "text": f"Rule: {rule_code}", "size": "xxs", "color": "#aaaaaa", "margin": "md"},
            ],
        },
        "footer": {
            "type": "box", "layout": "vertical", "spacing": "sm",
            "contents": [
                {"type": "button", "style": "primary", "color": meta["color"],
                 "action": {"type": "uri", "label": "🏥 ค้นหาคลินิกใกล้ฉัน", "uri": "https://line.me/R/app/placeholder"}},
                {"type": "button", "style": "secondary",
                 "action": {"type": "postback", "label": "🔄 ประเมินใหม่", "data": json.dumps({"action": "restart"})}},
            ],
        },
    }
    return FlexMessage(
        alt_text=f"ผลประเมิน: {meta['label']}",
        contents=FlexContainer.from_json(json.dumps(bubble)),
    )
