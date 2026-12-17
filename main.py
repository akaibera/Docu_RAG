
from fastapi import FastAPI
from dotenv import load_dotenv

from backend.database import Base, engine
from backend import models

from backend.api.document_routes import router as document_router
from backend.api.chat_routes import router as chat_router

load_dotenv()

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="DocuMind AI",
    description="Enterprise Document Intelligence Platform",
    version="1.0.0"
)

app.include_router(document_router)
app.include_router(chat_router)


@app.get("/")
def home():
    return {
        "application": "DocuMind AI",
        "status": "Running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }
