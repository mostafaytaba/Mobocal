import hashlib
import logging

from sqlalchemy import select

from app.db.session import SessionLocal
from app.modules.benchmarks.models import BenchmarkSource, BenchmarkTest, RawPage
from app.modules.benchmarks.schemas import BenchmarkResultIn
from app.modules.benchmarks.service import upsert_result
from app.modules.catalog.models import Product
from app.scrapers.base import RawItem
from app.scrapers.matching.resolver import resolve_product

logger = logging.getLogger(__name__)


async def ingest_item(source_slug: str, item: RawItem) -> None:
    """ذخیره خام + تطبیق + Upsert نتیجه؛ بدون ساخت محصول جدید."""
    async with SessionLocal() as session:
        source = await session.scalar(
            select(BenchmarkSource).where(BenchmarkSource.slug == source_slug)
        )
        if source is None:
            logger.warning("unknown source %s", source_slug)
            return

        html_hash = hashlib.sha256(item.source_url.encode()).hexdigest()
        exists = await session.scalar(
            select(RawPage.id).where(
                RawPage.source_id == source.id,
                RawPage.url == item.source_url,
                RawPage.html_hash == html_hash,
            )
        )
        if exists is None:
            session.add(
                RawPage(source_id=source.id, url=item.source_url, html_hash=html_hash)
            )
            await session.commit()

        product_id = await resolve_product(session, source.id, item)
        if product_id is None:
            logger.info("unmatched item from %s: %s", source_slug, item.source_name)
            return

        product = await session.get(Product, product_id)
        if product is None:
            return

        for metric_slug, value in item.metrics.items():
            test = await session.scalar(
                select(BenchmarkTest).where(BenchmarkTest.slug == metric_slug)
            )
            if test is None:
                continue
            await upsert_result(
                session,
                BenchmarkResultIn(
                    test_slug=test.slug,
                    product_slug=product.slug,
                    value=value,
                    version=item.version,
                    source_url=item.source_url,
                ),
            )
