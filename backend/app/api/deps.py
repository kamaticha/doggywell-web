"""Shared dependencies."""
from fastapi import Depends, HTTPException, Header
from sqlalchemy.orm import Session
from sqlalchemy import select

from ..db import get_db
from ..models import User


def get_or_create_user(line_user_id: str, db: Session) -> User:
    user = db.scalar(select(User).where(User.line_user_id == line_user_id))
    if not user:
        user = User(line_user_id=line_user_id)
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


def current_user_from_header(
    x_line_user_id: str = Header(..., alias="X-Line-User-Id"),
    db: Session = Depends(get_db),
) -> User:
    """
    LIFF frontend sends the LINE userId it got from liff.getProfile()
    in the X-Line-User-Id header. In production, verify with liff.getIDToken().
    """
    if not x_line_user_id:
        raise HTTPException(401, "Missing LINE user id")
    return get_or_create_user(x_line_user_id, db)
