"""ThinkBot API entry point.  Run:  uvicorn app.main:app --reload"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .database import init_db
from .errors import ok, register_error_handlers
from .routes import ALL_ROUTERS


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()  # creates tables and loads learning content
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.version,
    description="Backend for ThinkBot: Learn. Practise. Debug. Improve.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)
register_error_handlers(app)


@app.get("/api/health", tags=["health"])
def health():
    return ok({"status": "ok", "app": "ThinkBot", "version": settings.version})


for router in ALL_ROUTERS:
    app.include_router(router)
