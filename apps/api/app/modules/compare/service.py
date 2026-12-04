from collections import defaultdict
from typing import Any

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.cache import cache_get, cache_set
from app.core.config import get_settings
from app.modules.benchmarks.models import BenchmarkResult
from app.modules.catalog.models import Category, Product
from app.modules.catalog.schemas import ProductListItem
from app.modules.compare.models import ComputedScore
from app.modules.compare.schemas import (
    CompareCell,
    ComparedProduct,
    CompareOut,
    CompareRow,
)


def _normalize(value: float, best: float, higher_is_better: bool) -> float:
    if best <= 0:
        return 0.0
    ratio = value / best if higher_is_better else best / value if value > 0 else 0.0
    return round(min(ratio * 100.0, 100.0), 2)


def _weighted_overall(buckets: dict[str, float], weights: dict[str, float]) -> float | None:
    used = {bucket: weights.get(bucket, 0.0) for bucket in buckets}
    total_weight = sum(used.values())
    if total_weight <= 0:
        return None
    score = sum(buckets[bucket] * weight for bucket, weight in used.items()) / total_weight
    return round(score, 2)


async def compare(session: AsyncSession, ids: list[int]) -> CompareOut:
    settings = get_settings()
    ordered_ids = list(dict.fromkeys(ids))
    cache_key = "compare:" + ":".join(str(i) for i in sorted(ordered_ids))

    cached = await cache_get(cache_key)
    if cached:
        return CompareOut(**{**cached, "cached": True})

    products = list(
        (await session.scalars(select(Product).where(Product.id.in_(ordered_ids)))).unique().all()
    )
    by_id = {product.id: product for product in products}
    products = [by_id[i] for i in ordered_ids if i in by_id]

    results = (
        (await session.scalars(
            select(BenchmarkResult).where(BenchmarkResult.product_id.in_(ordered_ids))
        ))
        .unique()
        .all()
    )

    grouped: dict[int, list[BenchmarkResult]] = defaultdict(list)
    for result in results:
        grouped[result.test_id].append(result)

    rows: list[CompareRow] = []
    normalized_by_product: dict[int, dict[str, list[float]]] = {
        product.id: defaultdict(list) for product in products
    }

    for test_id in sorted(grouped, key=lambda tid: grouped[tid][0].test.slug):
        test = grouped[test_id][0].test
        values = {result.product_id: result for result in grouped[test_id]}
        present = [float(r.value) for r in values.values()]
        if not present:
            continue
        best = max(present) if test.higher_is_better else min(present)

        cells: list[CompareCell] = []
        for product in products:
            result = values.get(product.id)
            if result is None:
                cells.append(CompareCell(product_id=product.id))
                continue
            value = float(result.value)
            normalized = _normalize(value, best, test.higher_is_better)
            normalized_by_product[product.id][test.score_bucket].append(normalized)
            cells.append(
                CompareCell(
                    product_id=product.id,
                    value=value,
                    normalized=normalized,
                    is_winner=value == best,
                    version=result.version,
                )
            )

        rows.append(
            CompareRow(
                test_slug=test.slug,
                test_name=test.name,
                source_slug=test.source.slug,
                source_name=test.source.name,
                unit=test.unit,
                higher_is_better=test.higher_is_better,
                score_bucket=test.score_bucket,
                best_value=best,
                cells=cells,
            )
        )

    stored = {
        row.product_id: row.score
        for row in (
            await session.scalars(
                select(ComputedScore).where(ComputedScore.product_id.in_(ordered_ids))
            )
        ).all()
    }

    compared: list[ComparedProduct] = []
    for product in products:
        buckets = {
            bucket: round(sum(values) / len(values), 2)
            for bucket, values in normalized_by_product[product.id].items()
            if values
        }
        compared.append(
            ComparedProduct(
                product=ProductListItem.model_validate(product),
                overall_score=_weighted_overall(buckets, settings.score_weights),
                stored_score=stored.get(product.id),
                buckets=buckets,
            )
        )

    payload = CompareOut(products=compared, rows=rows, weights=settings.score_weights)
    await cache_set(cache_key, payload.model_dump(mode="json"))
    return payload


async def recompute_category_scores(session: AsyncSession, category_slug: str) -> int:
    """امتیاز کلی هر دستگاه را نسبت به بهترین مقدار کل دسته محاسبه و ذخیره می‌کند."""
    settings = get_settings()
    category = await session.scalar(select(Category).where(Category.slug == category_slug))
    if category is None:
        raise ValueError(f"category '{category_slug}' not found")

    products = list(
        (
            await session.scalars(
                select(Product).where(Product.category_id == category.id)
            )
        )
        .unique()
        .all()
    )
    product_ids = [product.id for product in products]
    if not product_ids:
        return 0

    results = (
        (
            await session.scalars(
                select(BenchmarkResult).where(BenchmarkResult.product_id.in_(product_ids))
            )
        )
        .unique()
        .all()
    )

    per_test: dict[int, list[BenchmarkResult]] = defaultdict(list)
    for result in results:
        per_test[result.test_id].append(result)

    normalized: dict[int, dict[str, list[float]]] = {pid: defaultdict(list) for pid in product_ids}
    for test_id, test_results in per_test.items():
        test = test_results[0].test
        present = [float(r.value) for r in test_results]
        best = max(present) if test.higher_is_better else min(present)
        for result in test_results:
            normalized[result.product_id][test.score_bucket].append(
                _normalize(float(result.value), best, test.higher_is_better)
            )

    written = 0
    for product in products:
        buckets = {
            bucket: round(sum(values) / len(values), 2)
            for bucket, values in normalized[product.id].items()
            if values
        }
        overall = _weighted_overall(buckets, settings.score_weights)
        if overall is None:
            continue
        stmt = (
            pg_insert(ComputedScore)
            .values(
                product_id=product.id,
                category_id=category.id,
                score=overall,
                weights=settings.score_weights,
                breakdown=buckets,
            )
            .on_conflict_do_update(
                constraint="uq_computed_score_product",
                set_={
                    "score": overall,
                    "weights": settings.score_weights,
                    "breakdown": buckets,
                },
            )
        )
        await session.execute(stmt)
        written += 1

    await session.commit()
    return written
