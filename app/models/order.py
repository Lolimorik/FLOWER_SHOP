"""Module for Flower Shop API."""

from sqlalchemy import Column, Integer, Float, ForeignKey, DateTime, String
from sqlalchemy.orm import relationship
from ..database import Base
from datetime import datetime

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    florist_id = Column(Integer, ForeignKey("florists.id"), nullable=True)
    order_date = Column(DateTime, default=datetime.utcnow)
    total_price = Column(Float, default=0.0)
    status = Column(String, default="pending")
    delivery_date = Column(DateTime, nullable=True)

    customer = relationship("Customer", back_populates="orders")
    florist = relationship("Florist")
    order_items = relationship("OrderItem", back_populates="order", lazy="joined")
