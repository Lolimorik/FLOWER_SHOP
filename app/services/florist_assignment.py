"""Module for Flower Shop API."""

from datetime import datetime, timedelta
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from ..models.florist import Florist
from ..models.work_schedule import WorkSchedule
from ..models.order import Order

def get_day_of_week_ru(date: datetime) -> str:
    """Возвращает день недели на русском"""
    days = {
        0: "Monday",
        1: "Tuesday",
        2: "Wednesday",
        3: "Thursday",
        4: "Friday",
        5: "Saturday",
        6: "Sunday"
    }
    return days[date.weekday()]

def get_position_priority(position: str) -> int:
    """Приоритет должности: чем выше, тем лучше"""
    priorities = {
        "lead": 3,
        "senior": 2,
        "junior": 1
    }
    return priorities.get(position.lower(), 0)

def get_available_florists(
    db: Session,
    delivery_date: datetime
) -> List[Florist]:
    """
    Находит флористов, доступных в указанную дату и время.
    Алгоритм:
    1. Определяем день недели
    2. Ищем графики работы на этот день
    3. Фильтруем флористов по времени
    """
    day_of_week = get_day_of_week_ru(delivery_date)
    delivery_time = delivery_date.time()

    # Получаем все графики на этот день
    schedules = db.query(WorkSchedule).filter(
        WorkSchedule.day_of_week == day_of_week,
        WorkSchedule.start_time <= delivery_time,
        WorkSchedule.end_time >= delivery_time
    ).all()

    # Получаем флористов из графиков
    available_florists = []
    for schedule in schedules:
        florist = db.query(Florist).filter(Florist.id == schedule.florist_id).first()
        if florist:
            available_florists.append(florist)

    return available_florists

def get_florist_order_count(
    db: Session,
    florist_id: int,
    delivery_date: datetime
) -> int:
    """
    Считает количество заказов у флориста на конкретную дату.
    Учитываем заказы в тот же день (±12 часов от времени доставки)
    """

    # Определяем начало и конец дня
    day_start = delivery_date.replace(hour=0, minute=0, second=0, microsecond=0)
    day_end = day_start + timedelta(days=1)

    # Считаем заказы флориста в этот день
    order_count = db.query(Order).filter(
        Order.florist_id == florist_id,
        Order.delivery_date >= day_start,
        Order.delivery_date < day_end,
        Order.status != "cancelled"
    ).count()

    return order_count

def calculate_florist_score(
    db: Session,
    florist: Florist,
    delivery_date: datetime,
    order_complexity: int = 1  # Сложность заказа (1-5)
) -> float:
    """
    Рассчитывает рейтинг флориста для назначения на заказ.

    Критерии:
    - Опыт: чем больше стаж, тем лучше (особенно для сложных заказов)
    - Должность: lead > senior > junior
    - Загруженность: меньше заказов = лучше

    Формула:
    score = (experience * complexity_weight) + position_priority - (order_count * 0.5)
    """
    experience_score = florist.experience_years * (0.5 + order_complexity * 0.3)
    position_score = get_position_priority(florist.position) * 2.0
    order_count = get_florist_order_count(db, florist.id, delivery_date)
    workload_penalty = order_count * 0.5

    total_score = experience_score + position_score - workload_penalty

    return total_score

def find_best_florist(
    db: Session,
    delivery_date: datetime,
    order_complexity: int = 1
) -> Tuple[Optional[Florist], float, dict]:
    """
    Главная функция: находит лучшего флориста для заказа.

    Возвращает:
    - florist: найденный флорист или None
    - score: итоговый рейтинг
    - details: детали расчета для демонстрации
    """

    # Шаг 1: Найти доступных флористов
    available_florists = get_available_florists(db, delivery_date)

    if not available_florists:
        return None, 0.0, {
            "error": "Нет доступных флористов на эту дату и время",
            "day_of_week": get_day_of_week_ru(delivery_date),
            "delivery_time": delivery_date.strftime("%H:%M")
        }

    # Шаг 2: Рассчитать рейтинг для каждого
    florist_scores = []
    for florist in available_florists:
        score = calculate_florist_score(db, florist, delivery_date, order_complexity)
        order_count = get_florist_order_count(db, florist.id, delivery_date)
        florist_scores.append({
            "florist": florist,
            "score": score,
            "details": {
                "florist_id": florist.id,
                "name": f"{florist.first_name} {florist.last_name}",
                "experience_years": florist.experience_years,
                "position": florist.position,
                "position_priority": get_position_priority(florist.position),
                "current_orders": order_count,
                "total_score": score
            }
        })

    # Шаг 3: Выбрать лучшего (максимальный score)
    best = max(florist_scores, key=lambda x: x["score"])

    return best["florist"], best["score"], best["details"]
