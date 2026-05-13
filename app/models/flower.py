"""Module for Flower Shop API."""

from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from ..database import Base

class Flower(Base):
    __tablename__ = "flowers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    color = Column(String)
    price = Column(Float, nullable=False)
    stock_quantity = Column(Integer, default=0)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=True)

    supplier = relationship("Supplier", back_populates="flowers")
    supplies = relationship("Supply", back_populates="flower")
    order_items = relationship("OrderItem", back_populates="flower")
