"""Module for Flower Shop API."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models.florist import Florist
from ..schemas.florist import FloristCreate, FloristUpdate, FloristResponse

router = APIRouter()

@router.get(
    "/",
    response_model=List[FloristResponse],
    summary="👩‍🌾 Список флористов",
    description="Возвращает список всех флористов с пагинацией.",
    responses={200: {"description": "Список флористов"}}
)
def get_florists(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(Florist).offset(skip).limit(limit).all()

@router.get(
    "/{florist_id}",
    response_model=FloristResponse,
    summary="👩‍🌾 Получить флориста по ID",
    responses={200: {"description": "Найден"}, 404: {"description": "Не найден"}}
)
def get_florist(florist_id: int, db: Session = Depends(get_db)):
    florist = db.query(Florist).filter(Florist.id == florist_id).first()
    if not florist:
        raise HTTPException(status_code=404, detail="Florist not found")
    return florist

@router.post(
    "/",
    response_model=FloristResponse,
    status_code=status.HTTP_201_CREATED,
    summary="👩‍🌾 Нанять флориста",
    description="Добавляет нового флориста. Должность: junior, senior или lead.",
    responses={201: {"description": "Создан"}, 422: {"description": "Ошибка валидации"}}
)
def create_florist(florist: FloristCreate, db: Session = Depends(get_db)):
    db_florist = Florist(**florist.model_dump())
    db.add(db_florist)
    db.commit()
    db.refresh(db_florist)
    return db_florist

@router.put(
    "/{florist_id}",
    response_model=FloristResponse,
    summary="👩‍🌾 Обновить данные флориста",
    responses={200: {"description": "Обновлён"}, 404: {"description": "Не найден"}}
)
def update_florist(florist_id: int, florist: FloristUpdate, db: Session = Depends(get_db)):
    db_florist = db.query(Florist).filter(Florist.id == florist_id).first()
    if not db_florist:
        raise HTTPException(status_code=404, detail="Florist not found")
    for field, value in florist.model_dump(exclude_unset=True).items():
        setattr(db_florist, field, value)
    db.commit()
    db.refresh(db_florist)
    return db_florist

@router.delete(
    "/{florist_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="👩‍🌾 Уволить флориста",
    responses={204: {"description": "Удалён"}, 404: {"description": "Не найден"}}
)
def delete_florist(florist_id: int, db: Session = Depends(get_db)):
    db_florist = db.query(Florist).filter(Florist.id == florist_id).first()
    if not db_florist:
        raise HTTPException(status_code=404, detail="Florist not found")
    db.delete(db_florist)
    db.commit()
