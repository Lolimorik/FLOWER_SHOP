"""Module for Flower Shop API."""

from fastapi import FastAPI
from .database import engine, Base
from .routers import flowers, florists, suppliers, supplies, customers, orders, work_schedules, auth, business

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Flower Shop API",
    description="API для управления цветочным магазином",
    version="1.0.0"
)

app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(flowers.router, prefix="/api/flowers", tags=["Flowers"])
app.include_router(florists.router, prefix="/api/florists", tags=["Florists"])
app.include_router(suppliers.router, prefix="/api/suppliers", tags=["Suppliers"])
app.include_router(supplies.router, prefix="/api/supplies", tags=["Supplies"])
app.include_router(customers.router, prefix="/api/customers", tags=["Customers"])
app.include_router(orders.router, prefix="/api/orders", tags=["Orders"])
app.include_router(work_schedules.router, prefix="/api/work-schedules", tags=["Work Schedules"])
app.include_router(business.router, prefix="/api/business", tags=["Business Logic"])

@app.get("/")
def root():
    return {"message": "Flower Shop API is running"}
