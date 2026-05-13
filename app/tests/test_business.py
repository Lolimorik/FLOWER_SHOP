"""Module for Flower Shop API."""

def test_assign_florist_success(client, auth_headers, sample_florist):
    # Добавляем график для флориста
    client.post("/api/work-schedules/", json={
        "florist_id": sample_florist["id"],
        "day_of_week": "Monday",
        "start_time": "09:00:00",
        "end_time": "18:00:00"
    })

    # Тестируем назначение
    response = client.post("/api/business/assign-florist", json={
        "delivery_date": "2026-05-11T15:00:00",  # Понедельник
        "order_complexity": 3
    }, headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert data["success"] == True
    assert data["best_florist"]["name"] == "Тест Флористов"
    assert data["day_of_week"] == "Monday"
    assert data["best_florist"]["position"] == "senior"

def test_assign_florist_no_available(client, auth_headers):
    # Без создания флористов и графиков
    response = client.post("/api/business/assign-florist", json={
        "delivery_date": "2026-05-11T15:00:00",
        "order_complexity": 1
    }, headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert data["success"] == False
    assert "Нет доступных" in data["message"]

def test_assign_florist_prefers_experienced(client, auth_headers):
    # Создаем двух флористов
    client.post("/api/florists/", json={
        "first_name": "Junior",
        "last_name": "Флорист",
        "experience_years": 1.0,
        "position": "junior"
    })
    client.post("/api/florists/", json={
        "first_name": "Senior",
        "last_name": "Флорист",
        "experience_years": 10.0,
        "position": "lead"
    })

    # Добавляем графики обоим на понедельник
    client.post("/api/work-schedules/", json={
        "florist_id": 1,
        "day_of_week": "Monday",
        "start_time": "09:00:00",
        "end_time": "18:00:00"
    })
    client.post("/api/work-schedules/", json={
        "florist_id": 2,
        "day_of_week": "Monday",
        "start_time": "09:00:00",
        "end_time": "18:00:00"
    })

    # Для сложного заказа должен выбрать более опытного
    response = client.post("/api/business/assign-florist", json={
        "delivery_date": "2026-05-11T15:00:00",
        "order_complexity": 5  # Очень сложный заказ
    }, headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert data["success"] == True
    # Должен выбрать lead с большим стажем
    assert "Senior" in data["best_florist"]["name"]
    assert data["best_florist"]["position"] == "lead"

def test_florist_availability_check(client, auth_headers, sample_florist):
    # Добавляем график
    client.post("/api/work-schedules/", json={
        "florist_id": sample_florist["id"],
        "day_of_week": "Tuesday",
        "start_time": "10:00:00",
        "end_time": "18:00:00"
    })

    # Проверяем доступность во вторник в рабочее время
    response = client.get(
        f"/api/business/florist-availability/{sample_florist['id']}?date=2026-05-12T14:00:00",
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["available"] == True

    # Проверяем недоступность в понедельник
    response = client.get(
        f"/api/business/florist-availability/{sample_florist['id']}?date=2026-05-11T14:00:00",
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["available"] == False
