import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.cache import cache_delete_pattern
from app.db.session import get_session
from app.modules.admin.schemas import ScraperRunOut
from app.modules.auth.models import AdminUser
from app.modules.auth.security import require_admin
from app.modules.benchmarks.models import BenchmarkSource, ScrapeRun
from app.modules.benchmarks.schemas import BenchmarkResultIn
from app.modules.benchmarks.service import upsert_result
from app.modules.catalog import service as catalog_service
from app.modules.catalog.models import Category, Product
from app.modules.catalog.schemas import (
    ProductCreate,
    ProductDetail,
    ProductUpdate,
)
from app.modules.chips.models import Chip
from app.modules.compare.service import recompute_category_scores

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_admin)])


@router.post("/products", response_model=ProductDetail, status_code=201)
async def create_product(
    payload: ProductCreate,
    session: AsyncSession = Depends(get_session),
    _: AdminUser = Depends(require_admin),
):
    try:
        product = await catalog_service.create_product(session, payload)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    await session.commit()
    product = await catalog_service.get_product_by_slug(session, product.slug)
    if product is None:
        raise HTTPException(status_code=500, detail="product vanished after create")
    await cache_delete_pattern("compare:*")
    return ProductDetail.model_validate(product)


@router.patch("/products/{product_id}", response_model=ProductDetail)
async def update_product(
    product_id: int,
    payload: ProductUpdate,
    session: AsyncSession = Depends(get_session),
    _: AdminUser = Depends(require_admin),
):
    product = await session.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="product not found")

    if payload.chip_slug is not None:
        chip = await session.scalar(select(Chip).where(Chip.slug == payload.chip_slug))
        if chip is None:
            raise HTTPException(status_code=422, detail=f"chip '{payload.chip_slug}' not found")
        product.chip_id = chip.id

    for field in ("name", "release_date", "status", "data_status", "image_url", "specs"):
        value = getattr(payload, field)
        if value is not None:
            setattr(product, field, value)

    category = await session.get(Category, product.category_id)
    product.completeness = catalog_service.compute_completeness(
        product.specs, category.spec_schema if category else None
    )

    await session.commit()
    product = await catalog_service.get_product_by_slug(session, product.slug)
    if product is None:
        raise HTTPException(status_code=500, detail="product vanished after update")
    await cache_delete_pattern("compare:*")
    return ProductDetail.model_validate(product)


@router.post("/benchmarks/results", status_code=201)
async def create_benchmark_result(
    payload: BenchmarkResultIn,
    session: AsyncSession = Depends(get_session),
    _: AdminUser = Depends(require_admin),
):
    try:
        result = await upsert_result(session, payload)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    await cache_delete_pattern("compare:*")
    return {"id": result.id, "value": float(result.value), "version": result.version}


@router.post("/scores/recompute")
async def recompute_scores(
    category: str,
    session: AsyncSession = Depends(get_session),
    _: AdminUser = Depends(require_admin),
):
    try:
        written = await recompute_category_scores(session, category)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    await cache_delete_pattern("compare:*")
    return {"category": category, "products_scored": written}


@router.post("/scrapers/{source_slug}/run", response_model=ScraperRunOut, status_code=202)
async def run_scraper(
    source_slug: str,
    product: str | None = None,
    session: AsyncSession = Depends(get_session),
    _: AdminUser = Depends(require_admin),
):
    source = await session.scalar(
        select(BenchmarkSource).where(BenchmarkSource.slug == source_slug)
    )
    if source is None:
        raise HTTPException(status_code=404, detail="source not found")

    run = ScrapeRun(source_id=source.id, status="queued")
    session.add(run)
    await session.commit()
    await session.refresh(run)

    queued = False
    try:
        from app.workers.celery_app import celery_app

        celery_app.send_task(
            "scrape.run",
            args=[source_slug, product],
            queue="scrapers",
        )
        queued = True
    except Exception as exc:  # the worker is optional
        logger.info("celery enqueue failed: %s", exc)

    return ScraperRunOut(
        id=run.id,
        source=source_slug,
        status="queued" if queued else "recorded",
        product=product,
        queued=queued,
    )
