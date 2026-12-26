
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.routes.upload import router as upload_router
from backend.routes.qa import router as qa_router
from backend.routes.documents import router as documents_router

app = FastAPI(
    title="MultiDoc RAG API",
    description="AI-powered Multi-Document Question Answering System",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8501",
        "http://127.0.0.1:8501",
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload_router, prefix="/api", tags=["Document Upload"])
app.include_router(qa_router, prefix="/api", tags=["Question Answering"])
app.include_router(documents_router, prefix="/api", tags=["Document Management"])


@app.get("/")
def home():
    return {
        "message": "Welcome to MultiDoc RAG API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "project": "MultiDoc RAG"
    }
