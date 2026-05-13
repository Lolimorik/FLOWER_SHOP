"""Module for Flower Shop API."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload
from typing import List
from ..database import get_db
from ..models.order import Order
from ..models.order_item import OrderItem
from ..models.flower import Flower
from ..models.user import User
from ..services.auth import get_current_user
from ..schemas.order import OrderCreate, OrderUpdate, OrderResponse

router = APIRouter()

@router.get("/", response_model=List[OrderResponse], summary="🛒 Все заказы")
def get_orders(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(Order).offset(skip).limit(limit).all()

@router.get("/{order_id}", response_model=OrderResponse, summary="🛒 Заказ по ID")
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@router.post(
    "/",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
    summary="🛒 Создать заказ",
    description="Создаёт заказ со списком товаров. Проверяет наличие на складе. Требуется авторизация.",
    responses={
        201: {"description": "Заказ создан"},
        400: {"description": "Недостаточно товара на складе"},
        401: {"description": "Требуется авторизация"},
        404: {"description": "Товар не найден"}
    }
)
def create_order(
    order: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)  # Требуем авторизацию
):
    # Создаем заказ
    db_order = Order(
        customer_id=order.customer_id,
        florist_id=order.florist_id,
        delivery_date=order.delivery_date,
        status=order.status
    )
    db.add(db_order)
    db.flush()  # Получаем ID заказа

    total_price = 0.0
    # Добавляем позиции заказа
    for item in order.items:
        flower = db.query(Flower).filter(Flower.id == item.flower_id).first()
        if not flower:
            db.rollback()
            raise HTTPException(status_code=404, detail=f"Flower with id {item.flower_id} not found")
        if flower.stock_quantity < item.quantity:
            db.rollback()
            raise HTTPException(status_code=400, detail=f"Not enough stock for flower {flower.name}")

        # Уменьшаем количество на складе
        flower.stock_quantity -= item.quantity

        order_item = OrderItem(
            order_id=db_order.id,
            flower_id=item.flower_id,
            quantity=item.quantity,
            price_per_unit=item.price_per_unit
        )
        db.add(order_item)
        total_price += item.quantity * item.price_per_unit

    db_order.total_price = total_price
    db.commit()
    db_order = db.query(Order).options(joinedload(Order.order_items)).filter(Order.id == db_order.id).first()
    return db_order

@router.put("/{order_id}", response_model=OrderResponse, summary="🛒 Обновить заказ")
def update_order(order_id: int, order: OrderUpdate, db: Session = Depends(get_db)):
    db_order = db.query(Order).filter(Order.id == order_id).first()
    if not db_order:
        raise HTTPException(status_code=404, detail="Order not found")
    for field, value in order.model_dump(exclude_unset=True).items():
        setattr(db_order, field, value)
    db.commit()
    db.refresh(db_order)
    return db_order

@router.delete("/{order_id}", status_code=status.HTTP_204_NO_CONTENT, summary="🛒 Удалить заказ")
def delete_order(order_id: int, db: Session = Depends(get_db)):
    db_order = db.query(Order).filter(Order.id == order_id).first()
    if not db_order:
        raise HTTPException(status_code=404, detail="Order not found")
    db.delete(db_order)
    db.commit()
