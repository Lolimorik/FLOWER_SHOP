"""Инициализация базы данных"""
from app.database import engine, Base
from app.models import *  # Импорт всех моделей для регистрации в Base.metadata

def init_database():
    print("Создание таблиц в базе данных...")
    Base.metadata.create_all(bind=engine)
    print("✅ Таблицы созданы успешно!")
    
    # Выведем список созданных таблиц
    tables = Base.metadata.tables.keys()
    print(f"\nСозданные таблицы ({len(tables)}):")
    for table in tables:
        print(f"  - {table}")

if __name__ == "__main__":
    init_database()