"""Module for Flower Shop API."""

from pydantic import BaseModel
from typing import Optional
from datetime import date

class FloristBase(BaseModel):
    first_name: str
    last_name: str
    experience_years: float = 0.0
    position: str
    hire_date: Optional[date] = None

class FloristCreate(FloristBase):
    pass

class FloristUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    experience_years: Optional[float] = None
    position: Optional[str] = None
    hire_date: Optional[date] = None

class FloristResponse(FloristBase):
    id: int

    class Config:
        from_attributes = True
