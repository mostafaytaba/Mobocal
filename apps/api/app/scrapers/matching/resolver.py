import difflib

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.benchmarks.models import MatchCandidate, UnmatchedItem
from app.modules.catalog.models import Brand, Product, ProductAlias, ProductVariant
from app.scrapers.base import RawItem
from app.scrapers.matching.normalize import normalize_name

AUTO_THRESHOLD = 93.0
REVIEW_THRESHOLD = 80.0


def token_sort_ratio(left: str, right: str) -> float:
    a = " ".join(sorted(left.split()))
    b = " ".join(sorted(right.split()))
    return difflib.SequenceMatcher(None, a, b).ratio() * 100.0


async def resolve_product(session: AsyncSession, source_id: int, item: RawItem) -> int | None:
    """alias → کد مدل → fuzzy؛ نتیجه‌های نامطمئن به صف بازبینی می‌روند."""
    norm = normalize_name(item.source_name, item.brand)

    alias = await session.scalar(
        select(ProductAlias).where(
            ProductAlias.source_id == source_id, ProductAlias.alias_norm == norm
        )
    )
    if alias is not None:
        return alias.product_id

    if item.model_code:
        variant = await session.scalar(
            select(ProductVariant).where(ProductVariant.model_code == item.model_code).limit(1)
        )
        if variant is not None:
            session.add(
                ProductAlias(product_id=variant.product_id, source_id=source_id, alias_norm=norm)
            )
            await session.commit()
            return variant.product_id

    stmt = select(Product.id, Product.name).join(Brand, Product.brand_id == Brand.id)
    if item.brand:
        stmt = stmt.where(Brand.slug == item.brand.lower())
    rows = (await session.execute(stmt)).all()
    candidates = {row.id: normalize_name(row.name, item.brand) for row in rows}

    best_id, best_score = None, 0.0
    for product_id, candidate_name in candidates.items():
        score = token_sort_ratio(norm, candidate_name)
        if score > best_score:
            best_id, best_score = product_id, score

    if best_id is not None and best_score >= AUTO_THRESHOLD:
        session.add(ProductAlias(product_id=best_id, source_id=source_id, alias_norm=norm))
        await session.commit()
        return best_id

    if best_id is not None and best_score >= REVIEW_THRESHOLD:
        session.add(
            MatchCandidate(
                source_id=source_id,
                raw_name=item.source_name,
                candidate_product_id=best_id,
                score=round(best_score, 2),
            )
        )
        await session.commit()
        return None

    session.add(
        UnmatchedItem(
            source_id=source_id,
            raw_name=item.source_name,
            payload={"metrics": item.metrics, "url": item.source_url},
        )
    )
    await session.commit()
    return None
