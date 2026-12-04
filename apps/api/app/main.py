import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app import __version__
from app.core.cache import cache_ping
from app.core.config import get_settings
from app.core.logging import setup_logging
from app.db.session import engine
from app.modules.admin.router import router as admin_router
from app.modules.auth.router import router as auth_router
from app.modules.benchmarks.router import router as benchmarks_router
from app.modules.catalog.router import router as catalog_router
from app.modules.chips.router import router as chips_router
from app.modules.compare.router import router as compare_router
from app.modules.search.router import router as search_router

settings = get_settings()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    setup_logging()
    if os.getenv("MOBOCAL_RESET_TWO_PHONES") == "1":
        try:
            from app.db.seed_two_phones import reset

            result = await reset()
            logger.info("one-time reset to two phones: %s", result)
        except Exception as exc:  # noqa: BLE001
            logger.exception("one-time reset failed: %s", exc)
    if os.getenv("MOBOCAL_UPSERT_PHONES") == "1":
        try:
            from app.db.upsert_phones import upsert_phones

            result = await upsert_phones()
            logger.info("phone catalog upsert: %s", result)
        except Exception as exc:  # noqa: BLE001
            logger.exception("phone catalog upsert failed: %s", exc)
    yield
    await engine.dispose()


app = FastAPI(
    title=settings.app_name,
    version=__version__,
    description="Mobocal phone comparison API - modular monolith",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", include_in_schema=False)
async def root():
    return {"name": settings.app_name, "version": __version__, "docs": "/docs"}


@app.get("/health", tags=["system"])
async def health():
    database_ok = True
    try:
        async with engine.connect() as connection:
            await connection.execute(text("select 1"))
    except Exception:
        database_ok = False
    redis_ok = await cache_ping()
    return {
        "status": "ok" if database_ok else "degraded",
        "database": database_ok,
        "redis": redis_ok,
        "environment": settings.environment,
        "version": __version__,
    }


for router in (
    catalog_router,
    chips_router,
    benchmarks_router,
    compare_router,
    search_router,
    auth_router,
    admin_router,
):
    app.include_router(router, prefix=settings.api_v1_prefix)
