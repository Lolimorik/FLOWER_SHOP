"""Module for Flower Shop API."""

def test_create_flower(client, auth_headers):
    response = client.post("/api/flowers/", json={
        "name": "Роза",
        "color": "Красный",
        "price": 150.0,
        "stock_quantity": 100
    })
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Роза"
    assert data["price"] == 150.0

def test_get_flowers(client, sample_flower):
    response = client.get("/api/flowers/")
    assert response.status_code == 200
    flowers = response.json()
    assert len(flowers) == 1
    assert flowers[0]["name"] == "Тестовая роза"

def test_get_flower_by_id(client, sample_flower):
    flower_id = sample_flower["id"]
    response = client.get(f"/api/flowers/{flower_id}")
    assert response.status_code == 200
    assert response.json()["name"] == "Тестовая роза"

def test_update_flower(client, sample_flower):
    flower_id = sample_flower["id"]
    response = client.put(f"/api/flowers/{flower_id}", json={
        "price": 200.0,
        "stock_quantity": 75
    })
    assert response.status_code == 200
    data = response.json()
    assert data["price"] == 200.0
    assert data["stock_quantity"] == 75

def test_delete_flower(client, sample_flower):
    flower_id = sample_flower["id"]
    response = client.delete(f"/api/flowers/{flower_id}")
    assert response.status_code == 204

    # Проверяем что удалился
    response = client.get(f"/api/flowers/{flower_id}")
    assert response.status_code == 404

def test_create_order_with_auth(client, auth_headers, sample_customer, sample_flower):
    response = client.post("/api/orders/", json={
        "customer_id": sample_customer["id"],
        "delivery_date": "2026-05-11T15:00:00",
        "items": [
            {
                "flower_id": sample_flower["id"],
                "quantity": 5,
                "price_per_unit": 100.0
            }
        ]
    }, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["total_price"] == 500.0
    assert len(data["items"]) == 1

def test_create_order_with_auth(client, auth_headers, sample_customer, sample_flower):
    """Тест создания заказа с авторизацией"""
    response = client.post("/api/orders/", json={
        "customer_id": sample_customer["id"],
        "delivery_date": "2026-05-11T15:00:00",
        "items": [
            {
                "flower_id": sample_flower["id"],
                "quantity": 5,
                "price_per_unit": 100.0
            }
        ]
    }, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["total_price"] == 500.0
    assert data["status"] == "pending"
    assert data["customer_id"] == sample_customer["id"]
    # Проверяем, что заказ создан и доступен
    assert "id" in data
