"""FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.api.routes import chat, sessions, upload, documents, synthesis, export
from app.db.postgres import init_db, close_db
from app.db.cleanup import start_cleanup_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    start_cleanup_scheduler()
    yield
    await close_db()


app = FastAPI(
    title="Lens AI API",
    description="Research Agent Platform Backend",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router, prefix="/api", tags=["chat"])
app.include_router(sessions.router, prefix="/api", tags=["sessions"])
app.include_router(upload.router, prefix="/api", tags=["upload"])
app.include_router(documents.router, prefix="/api", tags=["documents"])
app.include_router(synthesis.router, prefix="/api", tags=["synthesis"])
app.include_router(export.router, prefix="/api", tags=["export"])


@app.get("/health")
async def health():
    return {"status": "ok"}
