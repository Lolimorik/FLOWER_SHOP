"""Module for Flower Shop API."""

from pydantic import BaseModel
from typing import Optional
from datetime import time

class WorkScheduleBase(BaseModel):
    florist_id: int
    day_of_week: str
    start_time: time
    end_time: time

class WorkScheduleCreate(WorkScheduleBase):
    pass

class WorkScheduleUpdate(BaseModel):
    florist_id: Optional[int] = None
    day_of_week: Optional[str] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None

class WorkScheduleResponse(WorkScheduleBase):
    id: int

    class Config:
        from_attributes = True
