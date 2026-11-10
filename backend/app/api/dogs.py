"""CRUD for dog profiles (used by LIFF 'My Dog Profile' page)."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select

from ..db import get_db
from ..models import Dog, User
from .deps import current_user_from_header
from .schemas import DogCreate, DogUpdate, DogOut

router = APIRouter()


@router.get("", response_model=list[DogOut])
def list_dogs(user: User = Depends(current_user_from_header), db: Session = Depends(get_db)):
    rows = db.scalars(select(Dog).where(Dog.user_id == user.id).order_by(Dog.created_at)).all()
    return rows


@router.post("", response_model=DogOut)
def create_dog(payload: DogCreate, user: User = Depends(current_user_from_header), db: Session = Depends(get_db)):
    dog = Dog(user_id=user.id, **payload.model_dump())
    db.add(dog)
    db.commit()
    db.refresh(dog)
    return dog


@router.get("/{dog_id}", response_model=DogOut)
def get_dog(dog_id: int, user: User = Depends(current_user_from_header), db: Session = Depends(get_db)):
    dog = db.get(Dog, dog_id)
    if not dog or dog.user_id != user.id:
        raise HTTPException(404, "Dog not found")
    return dog


@router.put("/{dog_id}", response_model=DogOut)
def update_dog(dog_id: int, payload: DogUpdate, user: User = Depends(current_user_from_header), db: Session = Depends(get_db)):
    dog = db.get(Dog, dog_id)
    if not dog or dog.user_id != user.id:
        raise HTTPException(404, "Dog not found")
    for k, v in payload.model_dump().items():
        setattr(dog, k, v)
    db.commit()
    db.refresh(dog)
    return dog


@router.delete("/{dog_id}")
def delete_dog(dog_id: int, user: User = Depends(current_user_from_header), db: Session = Depends(get_db)):
    from ..models import DialogueSession, Assessment
    dog = db.get(Dog, dog_id)
    if not dog or dog.user_id != user.id:
        raise HTTPException(404, "Dog not found")
    # Manually cascade: delete sessions + assessments referencing this dog first
    db.query(Assessment).filter(Assessment.dog_id == dog_id).delete(synchronize_session=False)
    db.query(DialogueSession).filter(DialogueSession.dog_id == dog_id).delete(synchronize_session=False)
    db.delete(dog)
    db.commit()
    return {"ok": True}
