"""Module for Flower Shop API."""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class SupplyBase(BaseModel):
    supplier_id: int
    flower_id: int
    quantity: int
    cost_price: float
    supply_date: Optional[datetime] = None

class SupplyCreate(SupplyBase):
    pass

class SupplyUpdate(BaseModel):
    supplier_id: Optional[int] = None
    flower_id: Optional[int] = None
    quantity: Optional[int] = None
    cost_price: Optional[float] = None
    supply_date: Optional[datetime] = None

class SupplyResponse(SupplyBase):
    id: int

    class Config:
        from_attributes = True
