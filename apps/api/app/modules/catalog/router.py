from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.db.session import get_session
from app.modules.catalog import service
from app.modules.catalog.models import Brand, Category
from app.modules.catalog.schemas import (
    BrandBrief,
    CategoryOut,
    ProductBenchmarksOut,
    ProductDetail,
    ProductListItem,
    ProductListOut,
)

router = APIRouter(tags=["catalog"])


@router.get("/categories", response_model=list[CategoryOut])
async def list_categories(session: AsyncSession = Depends(get_session)):
    rows = await session.scalars(select(Category).order_by(Category.id))
    return list(rows)


@router.get("/brands", response_model=list[BrandBrief])
async def list_brands(session: AsyncSession = Depends(get_session)):
    rows = await session.scalars(select(Brand).order_by(Brand.name))
    return list(rows)


@router.get("/products", response_model=ProductListOut)
async def list_products(
    category: str | None = Query(None, description="slug دسته، مثلا phone"),
    brand: str | None = Query(None, description="slug برند، مثلا samsung"),
    q: str | None = Query(None, description="جستجوی ساده در نام"),
    chip: str | None = Query(None, description="slug چیپ"),
    year: int | None = Query(None, ge=2000, le=2100),
    min_ram: int | None = Query(None, ge=1, le=64),
    max_ram: int | None = Query(None, ge=1, le=64),
    min_battery: int | None = Query(None, ge=100, le=30000),
    status: str | None = Query(None),
    sort: str = Query("newest", pattern="^(newest|oldest|name|name_desc)$"),
    cursor: str | None = Query(None),
    limit: int = Query(20, ge=1, le=100),
    session: AsyncSession = Depends(get_session),
):
    rows, next_cursor, has_more = await service.list_products(
        session,
        category=category,
        brand=brand,
        q=q,
        chip=chip,
        year=year,
        min_ram=min_ram,
        max_ram=max_ram,
        min_battery=min_battery,
        status=status,
        sort=sort,
        cursor=cursor,
        limit=limit,
    )
    return ProductListOut(
        items=[ProductListItem.model_validate(product) for product in rows],
        next_cursor=next_cursor,
        has_more=has_more,
    )


@router.get("/products/{slug}", response_model=ProductDetail)
async def get_product(
    slug: str,
    category: str | None = Query(None),
    session: AsyncSession = Depends(get_session),
):
    product = await service.get_product_by_slug(session, slug, category)
    if product is None:
        raise HTTPException(status_code=404, detail="product not found")
    return ProductDetail.model_validate(product)


@router.get("/products/{slug}/benchmarks", response_model=ProductBenchmarksOut)
async def get_product_benchmarks(
    slug: str,
    category: str | None = Query(None),
    session: AsyncSession = Depends(get_session),
):
    product = await service.get_product_by_slug(session, slug, category)
    if product is None:
        raise HTTPException(status_code=404, detail="product not found")
    results = await service.get_product_benchmarks(session, product.id)
    return ProductBenchmarksOut(
        product=ProductListItem.model_validate(product), results=results
    )


@router.get("/config/score-weights")
async def score_weights():
    settings = get_settings()
    return {"weights": settings.score_weights, "compare_max_items": settings.compare_max_items}
