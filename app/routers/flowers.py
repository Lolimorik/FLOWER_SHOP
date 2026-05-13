"""Module for Flower Shop API."""

from fastapi import APIRouter, Depends, HTTPException, status, Query, Path
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models.flower import Flower
from ..schemas.flower import FlowerCreate, FlowerUpdate, FlowerResponse

router = APIRouter()

@router.get(
    "/",
    response_model=List[FlowerResponse],
    summary="Получить список цветов",
    description="Возвращает список всех цветов в каталоге с возможностью пагинации.",
    response_description="Список цветов успешно получен",
    responses={
        200: {"description": "Успешный ответ", "content": {"application/json": {"example": [{"id": 1, "name": "Роза", "color": "Красный", "price": 150.0, "stock_quantity": 100, "supplier_id": None}]}}},
        500: {"description": "Внутренняя ошибка сервера"}
    }
)
def get_flowers(
    skip: int = Query(0, description="Пропустить указанное количество записей", ge=0),
    limit: int = Query(100, description="Максимальное количество записей в ответе", le=1000),
    db: Session = Depends(get_db)
):
    """Возвращает список всех цветов."""
    flowers = db.query(Flower).offset(skip).limit(limit).all()
    return flowers

@router.get(
    "/{flower_id}",
    response_model=FlowerResponse,
    summary="Получить цветок по ID",
    description="Возвращает информацию о конкретном цветке по его идентификатору.",
    responses={
        200: {"description": "Цветок найден"},
        404: {"description": "Цветок не найден", "content": {"application/json": {"example": {"detail": "Flower not found"}}}}
    }
)
def get_flower(
    flower_id: int = Path(..., description="ID цветка", ge=1),
    db: Session = Depends(get_db)
):
    """Возвращает цветок по ID."""
    flower = db.query(Flower).filter(Flower.id == flower_id).first()
    if not flower:
        raise HTTPException(status_code=404, detail="Flower not found")
    return flower

@router.post(
    "/",
    response_model=FlowerResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать новый цветок",
    description="Добавляет новый цветок в каталог магазина.",
    response_description="Цветок успешно создан",
    responses={
        201: {"description": "Цветок создан"},
        422: {"description": "Ошибка валидации", "content": {"application/json": {"example": {"detail": [{"loc": ["body", "price"], "msg": "value is not a valid float", "type": "type_error.float"}]}}}}
    }
)
def create_flower(
    flower: FlowerCreate,
    db: Session = Depends(get_db)
):
    """Создаёт новый цветок."""
    db_flower = Flower(**flower.model_dump())
    db.add(db_flower)
    db.commit()
    db.refresh(db_flower)
    return db_flower

@router.put(
    "/{flower_id}",
    response_model=FlowerResponse,
    summary="Обновить информацию о цветке",
    description="Обновляет данные существующего цветка. Можно передать только те поля, которые нужно изменить.",
    responses={
        200: {"description": "Цветок обновлён"},
        404: {"description": "Цветок не найден"}
    }
)
def update_flower(
    flower_id: int = Path(..., description="ID цветка для обновления", ge=1),
    flower: FlowerUpdate = None,
    db: Session = Depends(get_db)
):
    """Обновляет информацию о цветке."""
    db_flower = db.query(Flower).filter(Flower.id == flower_id).first()
    if not db_flower:
        raise HTTPException(status_code=404, detail="Flower not found")

    update_data = flower.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_flower, field, value)

    db.commit()
    db.refresh(db_flower)
    return db_flower

@router.delete(
    "/{flower_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить цветок",
    description="Удаляет цветок из каталога по его ID.",
    responses={
        204: {"description": "Цветок успешно удалён"},
        404: {"description": "Цветок не найден"}
    }
)
def delete_flower(
    flower_id: int = Path(..., description="ID цветка для удаления", ge=1),
    db: Session = Depends(get_db)
):
    """Удаляет цветок."""
    db_flower = db.query(Flower).filter(Flower.id == flower_id).first()
    if not db_flower:
        raise HTTPException(status_code=404, detail="Flower not found")

    db.delete(db_flower)
    db.commit()
    return None
