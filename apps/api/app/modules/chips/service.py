from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.catalog.models import Product
from app.modules.chips.models import Chip


async def get_chip_by_slug(session: AsyncSession, slug: str) -> Chip | None:
    return await session.scalar(select(Chip).where(Chip.slug == slug))


async def list_products_for_chip(
    session: AsyncSession, chip_id: int, limit: int = 50
) -> list[Product]:
    stmt = (
        select(Product)
        .where(Product.chip_id == chip_id)
        .order_by(Product.release_date.desc().nullslast(), Product.id.desc())
        .limit(limit)
    )
    return list((await session.scalars(stmt)).unique().all())
