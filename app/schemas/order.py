"""Module for Flower Shop API."""

from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from .order_item import OrderItemCreate, OrderItemResponse

class OrderBase(BaseModel):
    customer_id: int
    florist_id: Optional[int] = None
    delivery_date: Optional[datetime] = None
    status: str = "pending"

class OrderCreate(OrderBase):
    items: List[OrderItemCreate] = []

class OrderUpdate(BaseModel):
    customer_id: Optional[int] = None
    florist_id: Optional[int] = None
    delivery_date: Optional[datetime] = None
    status: Optional[str] = None

class OrderResponse(OrderBase):
    id: int
    order_date: datetime
    total_price: float
    items: List[OrderItemResponse] = []

    class Config:
        from_attributes = True
