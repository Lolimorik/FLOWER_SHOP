"""Module for Flower Shop API."""

import pytest
import sys
import os

# Добавляем корень проекта в путь
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.main import app

# Создаем тестовую БД в памяти
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_flower_shop.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture
def client():
    # Создаем таблицы перед тестами
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c
    # Очищаем после тестов
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def auth_token(client):
    """Создает пользователя и возвращает токен"""
    # Регистрируем пользователя
    client.post("/auth/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "testpass123"
    })
    # Логинимся
    response = client.post("/auth/login", data={
        "username": "testuser",
        "password": "testpass123"
    })
    token = response.json()["access_token"]
    return token

@pytest.fixture
def auth_headers(auth_token):
    """Заголовки с авторизацией"""
    return {"Authorization": f"Bearer {auth_token}"}

@pytest.fixture
def sample_florist(client):
    """Создает тестового флориста"""
    response = client.post("/api/florists/", json={
        "first_name": "Тест",
        "last_name": "Флористов",
        "experience_years": 5.0,
        "position": "senior",
        "hire_date": "2024-01-15"
    })
    return response.json()

@pytest.fixture
def sample_flower(client):
    """Создает тестовый цветок"""
    response = client.post("/api/flowers/", json={
        "name": "Тестовая роза",
        "color": "Красный",
        "price": 100.0,
        "stock_quantity": 50,
        "supplier_id": None
    })
    return response.json()

@pytest.fixture
def sample_customer(client):
    """Создает тестового покупателя"""
    response = client.post("/api/customers/", json={
        "first_name": "Тест",
        "last_name": "Покупатель",
        "phone": "+79999999999",
        "email": "customer@test.com"
    })
    return response.json()
