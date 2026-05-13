"""Module for Flower Shop API."""

from sqlalchemy import Column, Integer, String, Float, Date
from sqlalchemy.orm import relationship
from ..database import Base

class Florist(Base):
    __tablename__ = "florists"

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    experience_years = Column(Float, default=0)
    position = Column(String, nullable=False)  # junior, senior, lead
    hire_date = Column(Date)

    work_schedules = relationship("WorkSchedule", back_populates="florist")
