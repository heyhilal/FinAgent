
from fastapi import FastAPI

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
