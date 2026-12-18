"""FastAPI application entry point."""
import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.routes_generate import router as generate_router
from app.api.routes_health import router as health_router
from app.core.config import get_settings
from app.core.keep_alive import self_ping

FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    ping_task: asyncio.Task[None] | None = None
    if settings.app_env == "production" and settings.self_ping_url:
        ping_task = asyncio.create_task(self_ping(settings.self_ping_url))
    try:
        yield
    finally:
        if ping_task is not None:
            ping_task.cancel()
            try:
                await ping_task
            except asyncio.CancelledError:
                pass


def create_app() -> FastAPI:
    settings = get_settings()
    is_dev = settings.app_env == "development"

    app = FastAPI(title="Design Assistant", version="0.1.0", debug=is_dev, lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health_router, prefix="/api", tags=["health"])
    app.include_router(generate_router, prefix="/api", tags=["design"])

    # Serve frontend static files directly from FastAPI during development.
    if is_dev and FRONTEND_DIR.exists():
        app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")

    return app


app = create_app()
