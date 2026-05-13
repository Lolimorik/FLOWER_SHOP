"""Module for Flower Shop API."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models.supplier import Supplier
from ..schemas.supplier import SupplierCreate, SupplierUpdate, SupplierResponse

router = APIRouter()

@router.get(
    "/",
    response_model=List[SupplierResponse],
    summary="🚚 Список поставщиков",
    responses={200: {"description": "OK"}}
)
def get_suppliers(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    suppliers = db.query(Supplier).offset(skip).limit(limit).all()
    return suppliers

@router.get(
    "/{supplier_id}",
    response_model=SupplierResponse,
    summary="🚚 Поставщик по ID",
    responses={200: {"description": "OK"}, 404: {"description": "Не найден"}}
)
def get_supplier(supplier_id: int, db: Session = Depends(get_db)):
    supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")
    return supplier

@router.post(
    "/",
    response_model=SupplierResponse,
    status_code=status.HTTP_201_CREATED,
    summary="🚚 Добавить поставщика",
    responses={201: {"description": "Создан"}, 422: {"description": "Ошибка валидации"}}
)
def create_supplier(supplier: SupplierCreate, db: Session = Depends(get_db)):
    db_supplier = Supplier(**supplier.model_dump())
    db.add(db_supplier)
    db.commit()
    db.refresh(db_supplier)
    return db_supplier

@router.put(
    "/{supplier_id}",
    response_model=SupplierResponse,
    summary="🚚 Обновить поставщика",
    responses={200: {"description": "OK"}, 404: {"description": "Не найден"}}
)
def update_supplier(supplier_id: int, supplier: SupplierUpdate, db: Session = Depends(get_db)):
    db_supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not db_supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")

    update_data = supplier.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_supplier, field, value)

    db.commit()
    db.refresh(db_supplier)
    return db_supplier

@router.delete(
    "/{supplier_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="🚚 Удалить поставщика",
    responses={204: {"description": "Удалён"}, 404: {"description": "Не найден"}}
)
def delete_supplier(supplier_id: int, db: Session = Depends(get_db)):
    db_supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not db_supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")

    db.delete(db_supplier)
    db.commit()
    return None
