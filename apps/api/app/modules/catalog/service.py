import base64
import json
import re
import unicodedata
from datetime import datetime
from typing import Any

from sqlalchemy import Integer, Select, cast, func, select, tuple_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.benchmarks.models import BenchmarkResult
from app.modules.catalog.models import Brand, Category, Product, ProductVariant
from app.modules.catalog.schemas import BenchmarkRow
from app.modules.chips.models import Chip

SORT_COLUMNS: dict[str, tuple[Any, bool]] = {
    "newest": (Product.created_at, True),
    "oldest": (Product.created_at, False),
    "name": (Product.name, False),
    "name_desc": (Product.name, True),
}


def slugify(value: str) -> str:
    text = unicodedata.normalize("NFKD", value)
    text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE).strip().lower()
    return re.sub(r"[\s_-]+", "-", text)


def canonical_key(brand_slug: str, name: str) -> str:
    return f"{brand_slug}|{slugify(name)}"


def flatten_specs(specs: dict[str, Any], prefix: str = "") -> dict[str, Any]:
    flat: dict[str, Any] = {}
    for key, value in (specs or {}).items():
        path = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict):
            flat.update(flatten_specs(value, path))
        else:
            flat[path] = value
    return flat


def compute_completeness(specs: dict[str, Any], spec_schema: dict[str, Any] | None) -> float:
    required = [str(path) for path in (spec_schema or {}).get("required", [])]
    if not required:
        return 0.0
    flat = flatten_specs(specs)
    filled = sum(1 for path in required if flat.get(path) not in (None, "", []))
    return round(filled / len(required), 4)


def _encode_cursor(value: Any, row_id: int) -> str:
    payload = {"v": value.isoformat() if isinstance(value, datetime) else value, "id": row_id}
    return base64.urlsafe_b64encode(json.dumps(payload).encode()).decode()


def _decode_cursor(cursor: str) -> tuple[Any, int]:
    payload = json.loads(base64.urlsafe_b64decode(cursor.encode()).decode())
    return payload["v"], int(payload["id"])


def _apply_filters(stmt: Select, params: dict[str, Any]) -> Select:
    if params.get("category"):
        stmt = stmt.join(Category, Product.category_id == Category.id).where(
            Category.slug == params["category"]
        )
    if params.get("brand"):
        stmt = stmt.join(Brand, Product.brand_id == Brand.id).where(Brand.slug == params["brand"])
    if params.get("q"):
        stmt = stmt.where(Product.name.ilike(f"%{params['q']}%"))
    if params.get("chip"):
        stmt = stmt.join(Chip, Product.chip_id == Chip.id).where(Chip.slug == params["chip"])
    if params.get("year"):
        stmt = stmt.where(func.extract("year", Product.release_date) == params["year"])
    if params.get("min_ram") is not None:
        stmt = stmt.where(
            cast(Product.specs["memory"]["ram_gb"].astext, Integer) >= params["min_ram"]
        )
    if params.get("max_ram") is not None:
        stmt = stmt.where(
            cast(Product.specs["memory"]["ram_gb"].astext, Integer) <= params["max_ram"]
        )
    if params.get("min_battery") is not None:
        stmt = stmt.where(
            cast(Product.specs["battery"]["capacity_mah"].astext, Integer)
            >= params["min_battery"]
        )
    if params.get("status"):
        stmt = stmt.where(Product.status == params["status"])
    return stmt


async def list_products(
    session: AsyncSession,
    *,
    category: str | None = None,
    brand: str | None = None,
    q: str | None = None,
    chip: str | None = None,
    year: int | None = None,
    min_ram: int | None = None,
    max_ram: int | None = None,
    min_battery: int | None = None,
    status: str | None = None,
    sort: str = "newest",
    cursor: str | None = None,
    limit: int = 20,
) -> tuple[list[Product], str | None, bool]:
    column, descending = SORT_COLUMNS.get(sort, SORT_COLUMNS["newest"])
    limit = max(1, min(limit, 100))

    stmt = select(Product)
    stmt = _apply_filters(
        stmt,
        {
            "category": category,
            "brand": brand,
            "q": q,
            "chip": chip,
            "year": year,
            "min_ram": min_ram,
            "max_ram": max_ram,
            "min_battery": min_battery,
            "status": status,
        },
    )

    if cursor:
        value, last_id = _decode_cursor(cursor)
        if column is Product.created_at:
            value = datetime.fromisoformat(value)
        if descending:
            stmt = stmt.where(tuple_(column, Product.id) < tuple_(value, last_id))
        else:
            stmt = stmt.where(tuple_(column, Product.id) > tuple_(value, last_id))

    if descending:
        stmt = stmt.order_by(column.desc(), Product.id.desc())
    else:
        stmt = stmt.order_by(column.asc(), Product.id.asc())

    stmt = stmt.limit(limit + 1)
    rows = list((await session.scalars(stmt)).unique().all())

    has_more = len(rows) > limit
    items = rows[:limit]
    next_cursor = None
    if has_more and items:
        last = items[-1]
        next_cursor = _encode_cursor(getattr(last, column.key), last.id)
    return items, next_cursor, has_more


async def get_product_by_slug(
    session: AsyncSession, slug: str, category: str | None = None
) -> Product | None:
    def _base():
        stmt = select(Product).options(selectinload(Product.variants))
        if category:
            stmt = stmt.join(Category, Product.category_id == Category.id).where(
                Category.slug == category
            )
        return stmt

    product = await session.scalar(
        _base().where(Product.slug == slug).order_by(Product.id.asc()).limit(1)
    )
    if product is not None:
        return product

    # Support NanoReview-style full slugs: brand-slug + product-slug
    brand_slug, sep, rest = slug.partition("-")
    if sep and rest:
        product = await session.scalar(
            _base()
            .join(Brand, Product.brand_id == Brand.id)
            .where(Brand.slug == brand_slug, Product.slug == rest)
            .order_by(Product.id.asc())
            .limit(1)
        )
    return product


async def get_product_benchmarks(
    session: AsyncSession, product_id: int
) -> list[BenchmarkRow]:
    stmt = (
        select(BenchmarkResult)
        .where(BenchmarkResult.product_id == product_id)
        .order_by(BenchmarkResult.test_id, BenchmarkResult.version)
    )
    rows = (await session.scalars(stmt)).unique().all()
    return [
        BenchmarkRow(
            test_slug=row.test.slug,
            test_name=row.test.name,
            source_slug=row.test.source.slug,
            source_name=row.test.source.name,
            unit=row.test.unit,
            higher_is_better=row.test.higher_is_better,
            score_bucket=row.test.score_bucket,
            version=row.version,
            value=float(row.value),
            source_url=row.source_url,
            measured_at=row.measured_at,
        )
        for row in rows
    ]


async def create_product(session: AsyncSession, payload: Any) -> Product:
    category = await session.scalar(select(Category).where(Category.slug == payload.category_slug))
    if category is None:
        raise ValueError(f"category '{payload.category_slug}' not found")
    brand = await session.scalar(select(Brand).where(Brand.slug == payload.brand_slug))
    if brand is None:
        raise ValueError(f"brand '{payload.brand_slug}' not found")

    chip_id = None
    if payload.chip_slug:
        chip = await session.scalar(select(Chip).where(Chip.slug == payload.chip_slug))
        if chip is None:
            raise ValueError(f"chip '{payload.chip_slug}' not found")
        chip_id = chip.id

    product = Product(
        category_id=category.id,
        brand_id=brand.id,
        slug=payload.slug or slugify(payload.name),
        name=payload.name,
        canonical_key=canonical_key(brand.slug, payload.name),
        release_date=payload.release_date,
        status=payload.status,
        data_status=payload.data_status,
        specs=payload.specs,
        chip_id=chip_id,
        image_url=payload.image_url,
        completeness=compute_completeness(payload.specs, category.spec_schema),
    )
    for variant in payload.variants:
        product.variants.append(ProductVariant(**variant.model_dump()))

    session.add(product)
    await session.flush()
    return product
