"""LINE Messaging API webhook."""
from __future__ import annotations
import json
import logging

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from sqlalchemy.orm import Session
from sqlalchemy import select, desc

from linebot.v3 import WebhookParser
from linebot.v3.exceptions import InvalidSignatureError
from linebot.v3.webhooks import MessageEvent, PostbackEvent, TextMessageContent, FollowEvent
from linebot.v3.messaging import (
    Configuration,
    ApiClient,
    MessagingApi,
    ReplyMessageRequest,
    TextMessage,
)

from ..core.config import settings
from ..db import get_db
from ..models import Dog, DialogueSession, User
from ..services import DialogueManager
from ..services.line_messages import build_quick_reply_message, build_triage_flex
from .deps import get_or_create_user

router = APIRouter()
log = logging.getLogger("doggywell.webhook")

_config = Configuration(access_token=settings.LINE_CHANNEL_ACCESS_TOKEN) if settings.LINE_CHANNEL_ACCESS_TOKEN else None
_parser = WebhookParser(settings.LINE_CHANNEL_SECRET) if settings.LINE_CHANNEL_SECRET else None


def _reply(reply_token: str, messages: list):
    if not _config:
        log.warning("LINE access token not set — skipping reply")
        return
    with ApiClient(_config) as c:
        MessagingApi(c).reply_message(
            ReplyMessageRequest(reply_token=reply_token, messages=messages)
        )


def _step_to_messages(step):
    if step.kind == "question":
        return [build_quick_reply_message(step)]
    if step.kind == "result":
        return [build_triage_flex(step)]
    return [TextMessage(text=step.text)]


def _active_session(db: Session, user: User) -> DialogueSession | None:
    return db.scalar(
        select(DialogueSession)
        .where(DialogueSession.user_id == user.id, DialogueSession.state != "DONE")
        .order_by(desc(DialogueSession.updated_at))
    )


def _welcome_text() -> str:
    return (
        "🐕 ยินดีต้อนรับสู่ DOGGYWELL!\n"
        "ฉันช่วยประเมินสุขภาพน้องหมาเบื้องต้นได้ค่ะ\n\n"
        "📌 ก่อนใช้งาน กรุณาเพิ่มข้อมูลน้องหมาที่เมนู 'โปรไฟล์' ก่อน\n"
        "แล้วพิมพ์อธิบายอาการได้เลย เช่น 'อ้วก 3 ครั้ง ท้องเสีย ซึม'"
    )


@router.post("/line")
async def line_webhook(
    request: Request,
    x_line_signature: str = Header(..., alias="X-Line-Signature"),
    db: Session = Depends(get_db),
):
    if not _parser:
        raise HTTPException(500, "LINE channel secret not configured")
    body = (await request.body()).decode("utf-8")
    try:
        events = _parser.parse(body, x_line_signature)
    except InvalidSignatureError:
        raise HTTPException(401, "Invalid signature")

    for event in events:
        line_user_id = event.source.user_id if event.source else None
        if not line_user_id:
            continue
        user = get_or_create_user(line_user_id, db)

        if isinstance(event, FollowEvent):
            _reply(event.reply_token, [TextMessage(text=_welcome_text())])
            continue

        if isinstance(event, PostbackEvent):
            _handle_postback(event, user, db)
            continue

        if isinstance(event, MessageEvent) and isinstance(event.message, TextMessageContent):
            _handle_text(event, user, db)
            continue

    return {"ok": True}


# ---- handlers ----
def _handle_text(event: MessageEvent, user: User, db: Session):
    text = event.message.text.strip()
    reply_token = event.reply_token

    if text in ("เริ่มใหม่", "ยกเลิก", "reset"):
        active = _active_session(db, user)
        if active:
            active.state = "ABORTED"
            db.commit()
        _reply(reply_token, [TextMessage(text="เริ่มใหม่ค่ะ 🐾 พิมพ์อาการของน้องหมามาได้เลย")])
        return

    # Pick a dog. For MVP: use the first dog registered.
    dog = db.scalar(select(Dog).where(Dog.user_id == user.id).order_by(Dog.created_at))
    if not dog:
        _reply(reply_token, [TextMessage(text="⚠️ ยังไม่มีข้อมูลน้องหมาค่ะ กรุณาเพิ่มที่เมนู 'โปรไฟล์' ก่อน")])
        return

    mgr = DialogueManager(db)
    active = _active_session(db, user)
    if active:
        step = mgr.handle_followup_text(active, text)
    else:
        _, step = mgr.start(user.id, dog.id, text)
    _reply(reply_token, _step_to_messages(step))


def _handle_postback(event: PostbackEvent, user: User, db: Session):
    reply_token = event.reply_token
    try:
        data = json.loads(event.postback.data)
    except Exception:
        return

    if data.get("action") == "restart":
        active = _active_session(db, user)
        if active:
            active.state = "ABORTED"
            db.commit()
        _reply(reply_token, [TextMessage(text="เริ่มใหม่ค่ะ 🐾 พิมพ์อาการของน้องหมามาได้เลย")])
        return

    if data.get("action") == "open_liff":
        # Rich Menu tapped → reply with a text message containing the LIFF URL.
        # LINE auto-converts URLs in chat to clickable links — and the user
        # confirmed tapping a LIFF URL in chat opens LIFF reliably (unlike
        # direct Rich Menu URI action which fails on cross-channel LIFF).
        page = data.get("page", "")
        liff_ids = {
            "profile":    settings.LIFF_ID_PROFILE,
            "assessment": settings.LIFF_ID_ASSESSMENT,
            "history":    settings.LIFF_ID_HISTORY,
            "kb":         settings.LIFF_ID_KB,
            "findvet":    settings.LIFF_ID_FINDVET,
        }
        page_meta = {
            "profile":    ("🐕", "โปรไฟล์น้องหมา",   "จัดการข้อมูลน้องหมาของคุณ"),
            "assessment": ("🩺", "ประเมินอาการ",     "เริ่มประเมินอาการน้องหมา"),
            "history":    ("📋", "ประวัติการประเมิน", "ดูประวัติที่เคยประเมินไว้"),
            "kb":         ("📚", "คลังความรู้",      "บทความโรคสุนัขที่ควรรู้"),
            "findvet":    ("🏥", "หาคลินิก",        "ค้นหาคลินิกสัตว์ใกล้ฉัน"),
        }
        liff_id = liff_ids.get(page)
        if not liff_id:
            _reply(reply_token, [TextMessage(text="⚠️ หน้าที่เลือกไม่ถูกต้อง")])
            return
        emoji, title, desc = page_meta.get(page, ("", page, ""))
        url = f"https://liff.line.me/{liff_id}"
        text = f"{emoji} {title}\n{desc}\n\n👇 แตะลิงก์ด้านล่างเพื่อเปิด\n{url}"
        _reply(reply_token, [TextMessage(text=text)])
        return

    if data.get("action") == "answer":
        active = _active_session(db, user)
        if not active:
            _reply(reply_token, [TextMessage(text="เซสชันหมดอายุแล้ว กรุณาเริ่มใหม่")])
            return
        mgr = DialogueManager(db)
        step = mgr.handle_answer(active, data["question_code"], data["value"])
        _reply(reply_token, _step_to_messages(step))
