import asyncio
import logging

from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(name="scrape.run")
def run_scraper(source_slug: str, product: str | None = None) -> dict:
    from app.scrapers.registry import get_scraper

    scraper = get_scraper(source_slug)
    if scraper is None:
        logger.warning("no scraper registered for %s", source_slug)
        return {"source": source_slug, "status": "no_scraper_registered"}
    return asyncio.run(scraper.run(product=product))


@celery_app.task(name="scores.recompute")
def recompute_scores(category: str) -> dict:
    from app.db.session import SessionLocal
    from app.modules.compare.service import recompute_category_scores

    async def _run() -> int:
        async with SessionLocal() as session:
            return await recompute_category_scores(session, category)

    return {"category": category, "products_scored": asyncio.run(_run())}
