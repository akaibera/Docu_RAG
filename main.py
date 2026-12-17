
from fastapi import FastAPI
from dotenv import load_dotenv

from backend.api.document_routes import router as document_router

load_dotenv()

app = FastAPI(
    title="DocuMind AI",
    description="Enterprise Document Intelligence Platform",
    version="1.0.0"
)

app.include_router(document_router)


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
