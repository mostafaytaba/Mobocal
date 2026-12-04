from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.catalog.models import Brand, Product


async def search_products(
    session: AsyncSession, query: str, limit: int = 10
) -> list[Product]:
    """جستجوی سریع با pg_trgm؛ Meilisearch در فاز بعد جایگزین می‌شود."""
    q = query.strip()
    if not q:
        return []
    like = f"%{q}%"
    similarity = func.similarity(Product.name, q)
    stmt = (
        select(Product)
        .join(Brand, Product.brand_id == Brand.id)
        .where(or_(Product.name.ilike(like), Brand.name.ilike(like), similarity > 0.15))
        .order_by(similarity.desc(), Product.name.asc())
        .limit(max(1, min(limit, 50)))
    )
    return list((await session.scalars(stmt)).unique().all())
