"""Module for Flower Shop API."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models.supply import Supply
from ..schemas.supply import SupplyCreate, SupplyUpdate, SupplyResponse

router = APIRouter()

@router.get("/", response_model=List[SupplyResponse], summary="📦 Список поставок")
def get_supplies(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(Supply).offset(skip).limit(limit).all()

@router.get("/{supply_id}", response_model=SupplyResponse, summary="📦 Поставка по ID")
def get_supply(supply_id: int, db: Session = Depends(get_db)):
    supply = db.query(Supply).filter(Supply.id == supply_id).first()
    if not supply:
        raise HTTPException(status_code=404, detail="Supply not found")
    return supply

@router.post("/", response_model=SupplyResponse, status_code=status.HTTP_201_CREATED, summary="📦 Оформить поставку")
def create_supply(supply: SupplyCreate, db: Session = Depends(get_db)):
    db_supply = Supply(**supply.model_dump())
    db.add(db_supply)
    db.commit()
    db.refresh(db_supply)
    return db_supply

@router.put("/{supply_id}", response_model=SupplyResponse, summary="📦 Обновить поставку")
def update_supply(supply_id: int, supply: SupplyUpdate, db: Session = Depends(get_db)):
    db_supply = db.query(Supply).filter(Supply.id == supply_id).first()
    if not db_supply:
        raise HTTPException(status_code=404, detail="Supply not found")
    for field, value in supply.model_dump(exclude_unset=True).items():
        setattr(db_supply, field, value)
    db.commit()
    db.refresh(db_supply)
    return db_supply

@router.delete("/{supply_id}", status_code=status.HTTP_204_NO_CONTENT, summary="📦 Удалить поставку")
def delete_supply(supply_id: int, db: Session = Depends(get_db)):
    db_supply = db.query(Supply).filter(Supply.id == supply_id).first()
    if not db_supply:
        raise HTTPException(status_code=404, detail="Supply not found")
    db.delete(db_supply)
    db.commit()
