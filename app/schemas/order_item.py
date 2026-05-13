"""Module for Flower Shop API."""

from pydantic import BaseModel
from typing import Optional

class OrderItemBase(BaseModel):
    flower_id: int
    quantity: int
    price_per_unit: float

class OrderItemCreate(OrderItemBase):
    pass

class OrderItemResponse(OrderItemBase):
    id: int
    order_id: int

    class Config:
        from_attributes = True
