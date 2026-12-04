from app.scrapers.base import BaseScraper


def get_scraper(source_slug: str) -> BaseScraper | None:
    """ثبت اسکرپرها؛ هر منبع جدید فقط یک import و یک کلید اینجا می‌خواهد."""
    return None
