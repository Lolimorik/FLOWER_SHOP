"""Проверка импорта всех модулей"""
import sys
sys.path.insert(0, '.')

def check_imports():
    errors = []
    
    # Проверяем конфиг
    try:
        from app.config import DATABASE_URL, SECRET_KEY
        print(f"✅ config.py - OK (DB: {DATABASE_URL})")
    except Exception as e:
        errors.append(f"❌ config.py: {e}")
    
    # Проверяем database
    try:
        from app.database import Base, get_db, engine
        print("✅ database.py - OK")
    except Exception as e:
        errors.append(f"❌ database.py: {e}")
    
    # Проверяем модели
    models = [
        ('app.models.flower', 'Flower'),
        ('app.models.florist', 'Florist'),
        ('app.models.supplier', 'Supplier'),
        ('app.models.supply', 'Supply'),
        ('app.models.customer', 'Customer'),
        ('app.models.order', 'Order'),
        ('app.models.order_item', 'OrderItem'),
        ('app.models.work_schedule', 'WorkSchedule'),
    ]
    
    for module_name, class_name in models:
        try:
            module = __import__(module_name, fromlist=[class_name])
            getattr(module, class_name)
            print(f"✅ {module_name} - OK")
        except Exception as e:
            errors.append(f"❌ {module_name}: {e}")
    
    # Проверяем схемы
    schemas = [
        ('app.schemas.flower', 'FlowerCreate', 'FlowerResponse'),
        ('app.schemas.florist', 'FloristCreate', 'FloristResponse'),
        ('app.schemas.supplier', 'SupplierCreate', 'SupplierResponse'),
        ('app.schemas.supply', 'SupplyCreate', 'SupplyResponse'),
        ('app.schemas.customer', 'CustomerCreate', 'CustomerResponse'),
        ('app.schemas.order', 'OrderCreate', 'OrderResponse'),
        ('app.schemas.order_item', 'OrderItemCreate', 'OrderItemResponse'),
        ('app.schemas.work_schedule', 'WorkScheduleCreate', 'WorkScheduleResponse'),
    ]
    
    for module_name, *classes in schemas:
        try:
            module = __import__(module_name, fromlist=list(classes))
            for cls in classes:
                getattr(module, cls)
            print(f"✅ {module_name} - OK")
        except Exception as e:
            errors.append(f"❌ {module_name}: {e}")
    
    # Проверяем роутеры
    routers = [
        'app.routers.flowers',
        'app.routers.florists',
        'app.routers.suppliers',
        'app.routers.supplies',
        'app.routers.customers',
        'app.routers.orders',
        'app.routers.work_schedules',
    ]
    
    for module_name in routers:
        try:
            module = __import__(module_name, fromlist=['router'])
            getattr(module, 'router')
            print(f"✅ {module_name} - OK")
        except Exception as e:
            errors.append(f"❌ {module_name}: {e}")
    
    # Проверяем main
    try:
        from app.main import app
        print("✅ main.py - OK")
        # Проверяем что все роутеры подключены
        routes = [route.path for route in app.routes]
        expected_prefixes = ['/auth', '/api/flowers', '/api/florists', '/api/suppliers', 
                            '/api/supplies', '/api/customers', '/api/orders', 
                            '/api/work-schedules', '/api/business']
        for prefix in expected_prefixes:
            if any(route.startswith(prefix) for route in routes):
                print(f"  ✅ Route {prefix} - подключен")
            else:
                errors.append(f"  ❌ Route {prefix} - НЕ подключен")
    except Exception as e:
        errors.append(f"❌ main.py: {e}")
    
    # Итоги
    print("\n" + "="*50)
    if errors:
        print(f"Найдено ошибок: {len(errors)}")
        for error in errors:
            print(f"  {error}")
    else:
        print("🎉 Все проверки пройдены успешно!")
    
    return len(errors) == 0

if __name__ == "__main__":
    success = check_imports()
    sys.exit(0 if success else 1)