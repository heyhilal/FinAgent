from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.categories import router as categories_router
from app.api.transactions import router as transactions_router
from app.api.budgets import router as budgets_router


app = FastAPI(
    title="FinAgent API",
    description="AI-powered Personal Finance Management API",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to FinAgent API!",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# API router'larını uygulamaya bağla
app.include_router(auth_router)
app.include_router(categories_router)
app.include_router(transactions_router)
app.include_router(budgets_router)