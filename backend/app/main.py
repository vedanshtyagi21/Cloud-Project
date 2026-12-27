"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import close_mongodb_connection, connect_to_mongodb
from app.services.seed import initialize_database


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Initialize persistent records on startup and close MongoDB on shutdown."""
    initialize_database(connect_to_mongodb())
    yield
    close_mongodb_connection()


app = FastAPI(
    title="NimbusLab API",
    description="A simulated IaaS management console for Cloud Hackathon 2026.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.get("/health")
def health_check() -> dict[str, str | int]:
    """Return the required hackathon health payload."""
    return {
        "roll_no": settings.roll_number,
        "problem": 1,
        "commit": settings.commit_hash,
    }
