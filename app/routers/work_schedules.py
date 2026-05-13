"""Module for Flower Shop API."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models.work_schedule import WorkSchedule
from ..schemas.work_schedule import WorkScheduleCreate, WorkScheduleUpdate, WorkScheduleResponse

router = APIRouter()

@router.get("/", response_model=List[WorkScheduleResponse], summary="📅 Графики работы")
def get_work_schedules(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(WorkSchedule).offset(skip).limit(limit).all()

@router.get("/{schedule_id}", response_model=WorkScheduleResponse, summary="📅 График по ID")
def get_work_schedule(schedule_id: int, db: Session = Depends(get_db)):
    schedule = db.query(WorkSchedule).filter(WorkSchedule.id == schedule_id).first()
    if not schedule:
        raise HTTPException(status_code=404, detail="Work schedule not found")
    return schedule

@router.post("/", response_model=WorkScheduleResponse, status_code=status.HTTP_201_CREATED, summary="📅 Добавить смену")
def create_work_schedule(schedule: WorkScheduleCreate, db: Session = Depends(get_db)):
    db_schedule = WorkSchedule(**schedule.model_dump())
    db.add(db_schedule)
    db.commit()
    db.refresh(db_schedule)
    return db_schedule

@router.put("/{schedule_id}", response_model=WorkScheduleResponse, summary="📅 Изменить смену")
def update_work_schedule(schedule_id: int, schedule: WorkScheduleUpdate, db: Session = Depends(get_db)):
    db_schedule = db.query(WorkSchedule).filter(WorkSchedule.id == schedule_id).first()
    if not db_schedule:
        raise HTTPException(status_code=404, detail="Work schedule not found")
    for field, value in schedule.model_dump(exclude_unset=True).items():
        setattr(db_schedule, field, value)
    db.commit()
    db.refresh(db_schedule)
    return db_schedule

@router.delete("/{schedule_id}", status_code=status.HTTP_204_NO_CONTENT, summary="📅 Удалить смену")
def delete_work_schedule(schedule_id: int, db: Session = Depends(get_db)):
    db_schedule = db.query(WorkSchedule).filter(WorkSchedule.id == schedule_id).first()
    if not db_schedule:
        raise HTTPException(status_code=404, detail="Work schedule not found")
    db.delete(db_schedule)
    db.commit()
