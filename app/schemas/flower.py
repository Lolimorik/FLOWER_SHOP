"""Module for Flower Shop API."""

from pydantic import BaseModel
from typing import Optional

class FlowerBase(BaseModel):
    name: str
    color: Optional[str] = None
    price: float
    stock_quantity: int = 0
    supplier_id: Optional[int] = None

class FlowerCreate(FlowerBase):
    pass

class FlowerUpdate(BaseModel):
    name: Optional[str] = None
    color: Optional[str] = None
    price: Optional[float] = None
    stock_quantity: Optional[int] = None
    supplier_id: Optional[int] = None

class FlowerResponse(FlowerBase):
    id: int

    class Config:
        from_attributes = True
