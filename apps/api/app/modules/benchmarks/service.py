from typing import Any

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.benchmarks.models import BenchmarkResult, BenchmarkTest
from app.modules.benchmarks.schemas import BenchmarkResultIn, RankingItem, TestOut
from app.modules.catalog.models import Category, Product
from app.modules.catalog.schemas import ProductListItem
from app.modules.chips.models import Chip


async def get_test_by_slug(session: AsyncSession, slug: str) -> BenchmarkTest | None:
    return await session.scalar(select(BenchmarkTest).where(BenchmarkTest.slug == slug))


def to_test_out(test: BenchmarkTest) -> TestOut:
    return TestOut(
        id=test.id,
        slug=test.slug,
        name=test.name,
        unit=test.unit,
        higher_is_better=test.higher_is_better,
        target_type=test.target_type,
        score_bucket=test.score_bucket,
        source_slug=test.source.slug,
        source_name=test.source.name,
    )


async def rankings(
    session: AsyncSession,
    test_slug: str,
    category: str | None = None,
    limit: int = 50,
) -> tuple[BenchmarkTest, list[RankingItem]] | None:
    test = await get_test_by_slug(session, test_slug)
    if test is None:
        return None

    stmt = (
        select(BenchmarkResult, Product)
        .join(Product, BenchmarkResult.product_id == Product.id)
        .where(BenchmarkResult.test_id == test.id)
    )
    if category:
        stmt = stmt.join(Category, Product.category_id == Category.id).where(
            Category.slug == category
        )
    order = BenchmarkResult.value.desc() if test.higher_is_better else BenchmarkResult.value.asc()
    stmt = stmt.order_by(order, Product.id.asc()).limit(max(1, min(limit, 200)))

    rows = (await session.execute(stmt)).unique().all()
    items = [
        RankingItem(
            rank=index + 1,
            value=float(result.value),
            version=result.version,
            product=ProductListItem.model_validate(product),
        )
        for index, (result, product) in enumerate(rows)
    ]
    return test, items


async def upsert_result(session: AsyncSession, payload: BenchmarkResultIn) -> BenchmarkResult:
    test = await get_test_by_slug(session, payload.test_slug)
    if test is None:
        raise ValueError(f"test '{payload.test_slug}' not found")

    product_id = None
    chip_id = None
    if payload.product_slug:
        product = await session.scalar(select(Product).where(Product.slug == payload.product_slug))
        if product is None:
            raise ValueError(f"product '{payload.product_slug}' not found")
        product_id = product.id
    if payload.chip_slug:
        chip = await session.scalar(select(Chip).where(Chip.slug == payload.chip_slug))
        if chip is None:
            raise ValueError(f"chip '{payload.chip_slug}' not found")
        chip_id = chip.id
    if (product_id is None) == (chip_id is None):
        raise ValueError("exactly one of product_slug or chip_slug is required")

    values: dict[str, Any] = {
        "test_id": test.id,
        "product_id": product_id,
        "chip_id": chip_id,
        "value": payload.value,
        "version": payload.version,
        "measured_at": payload.measured_at,
        "source_url": payload.source_url,
    }
    stmt = (
        pg_insert(BenchmarkResult)
        .values(**values)
        .on_conflict_do_update(
            constraint="uq_result",
            set_={
                "value": payload.value,
                "measured_at": payload.measured_at,
                "source_url": payload.source_url,
            },
        )
        .returning(BenchmarkResult.id)
    )
    result_id = await session.scalar(stmt)
    await session.commit()
    return await session.get(BenchmarkResult, result_id)
