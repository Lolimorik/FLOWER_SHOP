"""Module for Flower Shop API."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from ..database import get_db
from ..services.florist_assignment import find_best_florist, get_day_of_week_ru
from ..models.user import User
from ..services.auth import get_current_user

router = APIRouter()

class FloristAssignmentRequest(BaseModel):
    delivery_date: datetime
    order_complexity: int = 1  # Сложность заказа от 1 до 5

class FloristAssignmentResponse(BaseModel):
    success: bool
    message: str
    best_florist: Optional[dict] = None
    all_candidates: Optional[list] = None
    day_of_week: Optional[str] = None
    delivery_time: Optional[str] = None

@router.post(
    "/assign-florist",
    response_model=FloristAssignmentResponse,
    summary="🔍 Назначить оптимального флориста на заказ",
    description="""
    **Алгоритмическая бизнес-логика** — автоматически выбирает лучшего флориста для выполнения заказа.

    ### Как работает алгоритм:
    1. Определяет день недели для даты доставки
    2. Находит всех флористов, работающих в этот день и время
    3. Рассчитывает рейтинг каждого:
       - **Опыт:** `стаж × (0.5 + сложность × 0.3)` — для сложных заказов опыт важнее
       - **Должность:** lead = 6, senior = 4, junior = 2
       - **Загруженность:** `количество заказов × 0.5` вычитается из рейтинга
    4. Выбирает флориста с максимальным рейтингом

    ### Параметры сложности:
    - 1 — простой букет (розы в упаковке)
    - 3 — средний (свадебный букет)
    - 5 — сложный (авторская композиция, арка)
    """,
    responses={
        200: {
            "description": "Результат назначения",
            "content": {
                "application/json": {
                    "examples": {
                        "success": {
                            "summary": "Флорист назначен",
                            "value": {
                                "success": True,
                                "message": "Назначен флорист Анна Петрова",
                                "best_florist": {
                                    "florist_id": 1,
                                    "name": "Анна Петрова",
                                    "experience_years": 5.0,
                                    "position": "senior",
                                    "current_orders": 0,
                                    "total_score": 5.5
                                },
                                "day_of_week": "Monday",
                                "delivery_time": "15:00"
                            }
                        },
                        "no_available": {
                            "summary": "Нет доступных флористов",
                            "value": {
                                "success": False,
                                "message": "Нет доступных флористов на указанную дату и время",
                                "day_of_week": "Sunday",
                                "delivery_time": "03:00"
                            }
                        }
                    }
                }
            }
        },
        400: {"description": "Неверная сложность заказа (должна быть 1-5)"},
        401: {"description": "Требуется авторизация"}
    }
)
def assign_florist(
    request: FloristAssignmentRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Бизнес-эндпоинт: Назначение оптимального флориста на заказ.

    Алгоритм учитывает:
    - График работы флористов (по дням недели и времени)
    - Опыт работы (стаж в годах)
    - Должность (junior, senior, lead)
    - Текущую загруженность (количество заказов на день)
    - Сложность заказа (1-5, влияет на вес опыта в рейтинге)
    """

    if request.order_complexity < 1 or request.order_complexity > 5:
        raise HTTPException(status_code=400, detail="Сложность заказа должна быть от 1 до 5")

    # Находим лучшего флориста
    florist, score, details = find_best_florist(
        db,
        request.delivery_date,
        request.order_complexity
    )

    day_of_week = get_day_of_week_ru(request.delivery_date)

    if florist is None:
        return {
            "success": False,
            "message": "Нет доступных флористов на указанную дату и время",
            "day_of_week": day_of_week,
            "delivery_time": request.delivery_date.strftime("%H:%M")
        }

    # Для демонстрации покажем всех кандидатов с их рейтингами
    available_florists = find_best_florist.__wrapped__ if hasattr(find_best_florist, '__wrapped__') else None

    return {
        "success": True,
        "message": f"Назначен флорист {details['name']}",
        "best_florist": details,
        "day_of_week": day_of_week,
        "delivery_time": request.delivery_date.strftime("%H:%M")
    }

@router.get(
    "/florist-availability/{florist_id}",
    summary="📊 Проверить доступность флориста",
    description="Проверяет, работает ли флорист в указанную дату и время.",
    responses={
        200: {"description": "Результат проверки"},
        404: {"description": "Флорист не найден"}
    }
)
def check_florist_availability(
    florist_id: int,
    date: datetime,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Проверяет, доступен ли конкретный флорист в указанное время.
    """
    from ..models.florist import Florist
    from ..models.work_schedule import WorkSchedule
    from ..services.florist_assignment import get_day_of_week_ru

    florist = db.query(Florist).filter(Florist.id == florist_id).first()
    if not florist:
        raise HTTPException(status_code=404, detail="Флорист не найден")

    day_of_week = get_day_of_week_ru(date)
    schedule = db.query(WorkSchedule).filter(
        WorkSchedule.florist_id == florist_id,
        WorkSchedule.day_of_week == day_of_week,
        WorkSchedule.start_time <= date.time(),
        WorkSchedule.end_time >= date.time()
    ).first()

    if schedule:
        return {
            "available": True,
            "florist": f"{florist.first_name} {florist.last_name}",
            "day_of_week": day_of_week,
            "time": date.strftime("%H:%M"),
            "schedule": f"{schedule.start_time.strftime('%H:%M')} - {schedule.end_time.strftime('%H:%M')}"
        }
    else:
        return {
            "available": False,
            "florist": f"{florist.first_name} {florist.last_name}",
            "day_of_week": day_of_week,
            "time": date.strftime("%H:%M"),
            "message": "Флорист не работает в это время"
        }
