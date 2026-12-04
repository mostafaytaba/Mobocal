"""Idempotent insert/update of phones from ``phones_catalog``.

Unlike ``seed_two_phones.reset`` this never deletes a product; it only creates
or updates the phones present in the catalog. Missing brands and chips are
created automatically, so adding a phone is just a catalog edit.
"""

import asyncio
from datetime import date
from typing import Any

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.phones_catalog import PHONES
from app.db.session import SessionLocal
from app.modules.catalog.models import Brand, Category, Product, ProductVariant
from app.modules.chips.models import Chip


async def _ensure_brand(session: AsyncSession, slug: str, name: str) -> Brand:
    brand = await session.scalar(select(Brand).where(Brand.slug == slug))
    if brand is None:
        brand = Brand(slug=slug, name=name)
        session.add(brand)
        await session.flush()
    return brand


async def _ensure_chip(
    session: AsyncSession, chip_data: dict[str, Any], brand: Brand
) -> Chip:
    chip = await session.scalar(select(Chip).where(Chip.slug == chip_data["slug"]))
    chip_brand = brand
    if chip_data.get("brand_slug"):
        chip_brand = await _ensure_brand(
            session, chip_data["brand_slug"], chip_data.get("brand_name") or chip_data["brand_slug"]
        )

    if chip is None:
        chip = Chip(
            type="mobile_soc",
            brand_id=chip_brand.id,
            name=chip_data["name"],
            slug=chip_data["slug"],
            specs=chip_data.get("specs") or {},
        )
        session.add(chip)
        await session.flush()
    else:
        chip.name = chip_data["name"]
        if chip_data.get("specs"):
            chip.specs = chip_data["specs"]
        if chip.brand_id is None:
            chip.brand_id = chip_brand.id
    return chip


async def upsert_phones(session: AsyncSession | None = None) -> dict[str, Any]:
    owns_session = session is None
    if session is None:
        session = SessionLocal()

    created = 0
    updated = 0
    slugs: list[str] = []

    try:
        category = await session.scalar(select(Category).where(Category.slug == "phone"))
        if category is None:
            raise RuntimeError("category 'phone' is missing; run the base seed first")

        for entry in PHONES:
            brand = await _ensure_brand(
                session, entry["brand"]["slug"], entry["brand"]["name"]
            )
            chip = await _ensure_chip(session, entry["chip"], brand)

            product = await session.scalar(
                select(Product).where(
                    Product.slug == entry["slug"], Product.brand_id == brand.id
                )
            )
            if product is None:
                product = Product(
                    category_id=category.id,
                    brand_id=brand.id,
                    slug=entry["slug"],
                    name=entry["name"],
                    canonical_key=f"{brand.slug}|{entry['slug']}",
                )
                session.add(product)
                await session.flush()
                created += 1
            else:
                updated += 1

            product.name = entry["name"]
            product.release_date = date.fromisoformat(entry["release_date"])
            product.status = "available"
            product.data_status = "verified"
            product.specs = entry["specs"]
            product.chip_id = chip.id
            product.image_url = entry.get("image_url")
            product.completeness = 1.0

            await session.execute(
                delete(ProductVariant).where(ProductVariant.product_id == product.id)
            )
            session.add(
                ProductVariant(
                    product_id=product.id,
                    ram_gb=entry.get("ram_gb"),
                    storage_gb=entry.get("storage_gb"),
                    region="global",
                )
            )
            slugs.append(entry["slug"])

        await session.commit()
    finally:
        if owns_session:
            await session.close()

    return {"created": created, "updated": updated, "phones": slugs}


if __name__ == "__main__":
    print(asyncio.run(upsert_phones()))
