"""Базовая проверка API"""
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    print("✅ GET / - OK")

def test_create_supplier():
    response = client.post("/api/suppliers/", json={
        "name": "Test Supplier",
        "contact_phone": "+7 999 123-45-67",
        "email": "test@supplier.com",
        "address": "Moscow, Flower Street 1"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test Supplier"
    assert data["id"] == 1
    print("✅ POST /api/suppliers/ - OK")
    return data["id"]

def test_get_suppliers():
    response = client.get("/api/suppliers/")
    assert response.status_code == 200
    suppliers = response.json()
    assert len(suppliers) == 1
    print("✅ GET /api/suppliers/ - OK")

def test_get_supplier(supplier_id):
    response = client.get(f"/api/suppliers/{supplier_id}")
    assert response.status_code == 200
    assert response.json()["name"] == "Test Supplier"
    print(f"✅ GET /api/suppliers/{supplier_id} - OK")

def test_update_supplier(supplier_id):
    response = client.put(f"/api/suppliers/{supplier_id}", json={
        "name": "Updated Supplier"
    })
    assert response.status_code == 200
    assert response.json()["name"] == "Updated Supplier"
    print(f"✅ PUT /api/suppliers/{supplier_id} - OK")

def test_create_florist():
    response = client.post("/api/florists/", json={
        "first_name": "Иван",
        "last_name": "Иванов",
        "experience_years": 5.5,
        "position": "senior",
        "hire_date": "2024-01-15"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["first_name"] == "Иван"
    print("✅ POST /api/florists/ - OK")
    return data["id"]

def test_create_flower():
    response = client.post("/api/flowers/", json={
        "name": "Роза",
        "color": "Красный",
        "price": 150.0,
        "stock_quantity": 100,
        "supplier_id": 1
    })
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Роза"
    print("✅ POST /api/flowers/ - OK")
    return data["id"]

def test_create_customer():
    response = client.post("/api/customers/", json={
        "first_name": "Петр",
        "last_name": "Петров",
        "phone": "+7 999 999-99-99",
        "email": "petr@example.com"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["first_name"] == "Петр"
    print("✅ POST /api/customers/ - OK")
    return data["id"]

def test_create_work_schedule(florist_id):
    response = client.post("/api/work-schedules/", json={
        "florist_id": florist_id,
        "day_of_week": "Monday",
        "start_time": "09:00:00",
        "end_time": "18:00:00"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["day_of_week"] == "Monday"
    print("✅ POST /api/work-schedules/ - OK")
    return data["id"]

def test_create_supply():
    response = client.post("/api/supplies/", json={
        "supplier_id": 1,
        "flower_id": 1,
        "quantity": 50,
        "cost_price": 80.0
    })
    assert response.status_code == 201
    data = response.json()
    assert data["quantity"] == 50
    print("✅ POST /api/supplies/ - OK")
    return data["id"]

def test_create_order(customer_id):
    response = client.post("/api/orders/", json={
        "customer_id": customer_id,
        "florist_id": 1,
        "delivery_date": "2024-02-14T15:00:00",
        "items": [
            {
                "flower_id": 1,
                "quantity": 10,
                "price_per_unit": 150.0
            }
        ]
    })
    assert response.status_code == 201
    data = response.json()
    assert data["total_price"] == 1500.0
    assert len(data["items"]) == 1
    print("✅ POST /api/orders/ - OK")
    return data["id"]

def test_stock_decreased():
    """Проверяем что количество на складе уменьшилось"""
    response = client.get("/api/flowers/1")
    assert response.status_code == 200
    flower = response.json()
    assert flower["stock_quantity"] == 90  # 100 - 10
    print("✅ Stock decreased correctly - OK")

def test_delete_cascade():
    """Проверяем удаление"""
    # Удаляем заказ
    response = client.delete("/api/orders/1")
    assert response.status_code == 204
    print("✅ DELETE /api/orders/1 - OK")
    
    # Проверяем что заказ удален
    response = client.get("/api/orders/1")
    assert response.status_code == 404
    print("✅ Order deleted - OK")
    
    # Удаляем поставщика
    response = client.delete("/api/suppliers/1")
    assert response.status_code == 204
    print("✅ DELETE /api/suppliers/1 - OK")

def run_all_tests():
    print("=" * 50)
    print("ЗАПУСК ПРОВЕРКИ API")
    print("=" * 50)
    
    try:
        test_root()
        supplier_id = test_create_supplier()
        test_get_suppliers()
        test_get_supplier(supplier_id)
        test_update_supplier(supplier_id)
        
        florist_id = test_create_florist()
        flower_id = test_create_flower()
        customer_id = test_create_customer()
        work_schedule_id = test_create_work_schedule(florist_id)
        supply_id = test_create_supply()
        order_id = test_create_order(customer_id)
        
        test_stock_decreased()
        test_delete_cascade()
        
        print("\n✅ Все тесты пройдены!")
    except Exception as e:
        print(f"\n❌ Ошибка в тестах: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_all_tests()