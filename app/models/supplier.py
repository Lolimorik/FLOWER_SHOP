"""Module for Flower Shop API."""

from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from ..database import Base

class Supplier(Base):
    __tablename__ = "suppliers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    contact_phone = Column(String)
    email = Column(String)
    address = Column(String)

    flowers = relationship("Flower", back_populates="supplier")
    supplies = relationship("Supply", back_populates="supplier")
