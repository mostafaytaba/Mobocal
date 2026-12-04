"""Destructive reset of the database to the phones present in the catalog.

This module is only for the "only these phones" mode: every other product and
all benchmark results are deleted, then ``upsert_phones`` runs. To add a phone
without deleting the rest, use ``upsert_phones`` instead.
"""

import asyncio
from typing import Any

from sqlalchemy import delete, select

from app.db.phones_catalog import PHONES
from app.db.session import SessionLocal
from app.db.upsert_phones import upsert_phones
from app.modules.benchmarks.models import BenchmarkResult
from app.modules.catalog.models import Brand, Category, Product
from app.modules.compare.models import ComputedScore

KEEP_SLUGS = {entry["slug"] for entry in PHONES}


async def reset() -> dict[str, Any]:
    async with SessionLocal() as session:
        category = await session.scalar(select(Category).where(Category.slug == "phone"))
        if category is None:
            return {"error": "phone category missing"}

        brand_slugs = {entry["brand"]["slug"] for entry in PHONES}
        brand_ids = list(
            (
                await session.scalars(select(Brand.id).where(Brand.slug.in_(brand_slugs)))
            ).all()
        )
        if not brand_ids:
            return {"error": "brands missing"}

        await session.execute(delete(BenchmarkResult))
        await session.execute(delete(ComputedScore))
        await session.execute(
            delete(Product).where(
                Product.brand_id.in_(brand_ids), Product.slug.notin_(KEEP_SLUGS)
            )
        )
        await session.commit()

    result = await upsert_phones()
    return {"kept": sorted(KEEP_SLUGS), **result}


if __name__ == "__main__":
    print(asyncio.run(reset()))
