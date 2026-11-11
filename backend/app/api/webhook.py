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
from ..models import Dog, DialogueSession, User, VetHospital, Assessment
from ..services import DialogueManager
from ..services.line_messages import (
    build_quick_reply_message, build_triage_flex,
    build_vet_carousel, build_kb_carousel, build_dog_list_flex, build_history_carousel,
)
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


def _first_time_welcome() -> str:
    """First-time welcome — asks for the dog's name."""
    return (
        "สวัสดีค่ะ 🐾 นี่เป็นการใช้งานครั้งแรกใช่ไหมคะ?\n\n"
        "รบกวนพิมพ์ชื่อของน้องหมา เพื่อใช้ในการบันทึกประวัติ"
        "การตรวจสุขภาพและติดตามผลในครั้งถัดไปค่ะ "
        "ระบบจะบันทึกให้อัตโนมัติ"
    )


def _welcome_back_text(dog_name: str | None = None) -> str:
    """Returning user — no need to ask for name again."""
    hi = f"สวัสดี{' ' + dog_name if dog_name else ''}ค่ะ 🐾"
    return (
        f"{hi} ยินดีต้อนรับกลับมาค่ะ\n\n"
        "พิมพ์อาการของน้องหมาได้เลย เช่น\n"
        "- หมาไอเล็กน้อย วันนี้เป็นวันแรก กินน้ำกินข้าวได้ปกติ\n\n"
        "DOGGY จะประเมินให้อัตโนมัติค่ะ 🐾"
    )


def _ensure_dog_name_session(db: Session, user: User) -> None:
    """Create a WAITING_DOG_NAME session so the user's next text is saved as the dog's name."""
    # Reuse existing session if already waiting
    existing = db.scalar(
        select(DialogueSession)
        .where(DialogueSession.user_id == user.id, DialogueSession.state == "WAITING_DOG_NAME")
        .order_by(desc(DialogueSession.updated_at))
    )
    if existing:
        return
    session = DialogueSession(
        user_id=user.id, dog_id=None,
        state="WAITING_DOG_NAME",
        extracted_symptoms=[], answers={}, candidate_rules=[], asked_questions=[],
    )
    db.add(session)
    db.commit()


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
            # Check if user already has a dog in system (returning user)
            existing_dog = db.scalar(
                select(Dog).where(Dog.user_id == user.id).order_by(Dog.created_at)
            )
            if existing_dog:
                # Returning user — skip registration, show welcome back
                _reply(event.reply_token, [TextMessage(text=_welcome_back_text(existing_dog.name))])
            else:
                # First-time user — prime WAITING_DOG_NAME so the next message is saved as the name
                _ensure_dog_name_session(db, user)
                _reply(event.reply_token, [TextMessage(text=_first_time_welcome())])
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
        _reply(reply_token, [TextMessage(text="เริ่มใหม่! พิมพ์อาการของน้องหมามาได้เลย 🐾")])
        return

    mgr = DialogueManager(db)
    active = _active_session(db, user)

    # If an active session is waiting for a dog's name → treat text as name
    if active and active.state == "WAITING_DOG_NAME":
        step = mgr.handle_dog_name(active, text)
        _reply(reply_token, _step_to_messages(step))
        return

    dog = db.scalar(select(Dog).where(Dog.user_id == user.id).order_by(Dog.created_at))

    # No dogs → start registration (ask name)
    if not dog:
        _, step = mgr.start_with_dog_selection(user.id)
        _reply(reply_token, _step_to_messages(step))
        return

    # Continue an active assessment conversation
    if active and active.state not in ("DONE", "ABORTED"):
        step = mgr.handle_followup_text(active, text)
        _reply(reply_token, _step_to_messages(step))
        return

    # Fresh message with dog already registered → only START if it looks like a symptom
    from ..nlp import extract_symptoms, extract_context_answers
    if extract_symptoms(text) or extract_context_answers(text):
        _, step = mgr.start(user.id, dog.id, text)
        _reply(reply_token, _step_to_messages(step))
        return

    # Casual greeting / unknown input → friendly welcome back
    _reply(reply_token, [TextMessage(text=_welcome_back_text(dog.name))])


def _handle_postback(event: PostbackEvent, user: User, db: Session):
    reply_token = event.reply_token
    try:
        data = json.loads(event.postback.data)
    except Exception:
        return

    action = data.get("action")

    if action == "restart":
        active = _active_session(db, user)
        if active:
            active.state = "ABORTED"
            db.commit()
        _reply(reply_token, [TextMessage(text="เริ่มใหม่! พิมพ์อาการของน้องหมามาได้เลย 🐾")])
        return

    if action == "open_liff":
        # Rich Menu tapped → dispatch per-page chat-first handler
        page = data.get("page", "")
        _handle_rich_menu(page, event, user, db)
        return

    if action == "pick_dog_for_assessment":
        active = _active_session(db, user)
        if not active or active.state != "SELECT_DOG":
            _reply(reply_token, [TextMessage(text="การประเมินหมดเวลาแล้ว กดเมนู 'ประเมินอาการ' อีกครั้งนะ 🐾")])
            return
        mgr = DialogueManager(db)
        step = mgr.handle_dog_selection(active, int(data["dog_id"]))
        _reply(reply_token, _step_to_messages(step))
        return

    if action == "pick_dog_for_history":
        dog_id = int(data["dog_id"])
        _send_history_for_dog(event.reply_token, user, dog_id, db)
        return

    if action == "answer":
        active = _active_session(db, user)
        if not active:
            _reply(reply_token, [TextMessage(text="การประเมินหมดเวลาแล้ว เริ่มใหม่ได้เลย 🐾")])
            return
        mgr = DialogueManager(db)
        step = mgr.handle_answer(active, data["question_code"], data["value"])
        _reply(reply_token, _step_to_messages(step))


# ========== Rich Menu dispatcher (chat-first UX) ==========
def _handle_rich_menu(page: str, event, user: User, db: Session):
    reply_token = event.reply_token

    if page == "assessment":
        # Abort any stale session
        active = _active_session(db, user)
        if active:
            active.state = "ABORTED"
            db.commit()
        mgr = DialogueManager(db)
        _, step = mgr.start_with_dog_selection(user.id)
        _reply(reply_token, _step_to_messages(step))
        return

    if page == "profile":
        dogs = db.scalars(select(Dog).where(Dog.user_id == user.id).order_by(Dog.created_at)).all()
        liff_url = f"https://liff.line.me/{settings.LIFF_ID_PROFILE}"
        if not dogs:
            _reply(reply_token, [TextMessage(
                text=("🐕 ยังไม่มีข้อมูลน้องหมา\n\n"
                      "แตะลิงก์เพื่อเพิ่มน้องตัวแรก:\n" + liff_url))])
            return
        _reply(reply_token, [build_dog_list_flex(dogs, liff_url)])
        return

    if page == "history":
        dogs = db.scalars(select(Dog).where(Dog.user_id == user.id).order_by(Dog.created_at)).all()
        if not dogs:
            _reply(reply_token, [TextMessage(text="ยังไม่มีข้อมูลน้องหมาเลย เพิ่มน้องก่อนได้ไหม 🐕")])
            return
        if len(dogs) == 1:
            _send_history_for_dog(reply_token, user, dogs[0].id, db)
            return
        # Multiple dogs → quick reply
        items = []
        for d in dogs:
            items.append({
                "label": d.name[:20],
                "value": d.id,
                "question_code": "__history_dog__",   # placeholder
            })
        # Build custom postback with pick_dog_for_history
        from linebot.v3.messaging import QuickReply, QuickReplyItem, PostbackAction
        qr_items = []
        for d in dogs:
            payload = json.dumps({"action": "pick_dog_for_history", "dog_id": d.id}, ensure_ascii=False)
            qr_items.append(QuickReplyItem(action=PostbackAction(
                label=d.name[:20], data=payload, display_text=f"ประวัติของ {d.name}",
            )))
        _reply(reply_token, [TextMessage(
            text="📋 ดูประวัติของน้องตัวไหนคะ?",
            quick_reply=QuickReply(items=qr_items),
        )])
        return

    if page == "kb":
        _reply(reply_token, [build_kb_carousel()])
        return

    if page == "findvet":
        vets = db.scalars(select(VetHospital).limit(10)).all()
        if not vets:
            _reply(reply_token, [TextMessage(text="DOGGY ยังไม่มีข้อมูลคลินิกให้ตอนนี้ 🐾")])
            return
        _reply(reply_token, [build_vet_carousel(vets)])
        return

    _reply(reply_token, [TextMessage(text="DOGGY ไม่เข้าใจคำสั่งนี้ ลองเลือกเมนูด้านล่างดูนะ 🐾")])


def _send_history_for_dog(reply_token: str, user: User, dog_id: int, db: Session):
    dog = db.get(Dog, dog_id)
    if not dog or dog.user_id != user.id:
        _reply(reply_token, [TextMessage(text="ไม่เจอน้องตัวนี้ในระบบเลย 🐾")])
        return
    assessments = db.scalars(
        select(Assessment)
        .where(Assessment.user_id == user.id, Assessment.dog_id == dog_id)
        .order_by(desc(Assessment.created_at))
        .limit(10)
    ).all()
    if not assessments:
        _reply(reply_token, [TextMessage(text=f"{dog.name} ยังไม่มีประวัติการประเมินเลย 🐾")])
        return
    dog_map = {dog.id: dog.name}
    _reply(reply_token, [build_history_carousel(assessments, dog_map)])
