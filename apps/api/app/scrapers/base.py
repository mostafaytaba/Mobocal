from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class RawItem:
    """خروجی خام هر اسکرپر؛ همیشه با نام منبع و URL برای شفافیت."""

    source_name: str
    brand: str | None = None
    model_code: str | None = None
    metrics: dict[str, float] = field(default_factory=dict)
    version: str | None = None
    source_url: str = ""
    extra: dict[str, Any] = field(default_factory=dict)


class BaseScraper(ABC):
    """هر منبع یک ماژول مستقل؛ اسکرپر هرگز محصول نمی‌سازد (بخش ۱۸.۳ مستند)."""

    source_slug: str = ""
    rate_limit_seconds: tuple[float, float] = (2.0, 5.0)

    @abstractmethod
    async def fetch_index(self) -> list[str]:
        """لیست URL صفحه‌هایی که باید گرفته شود."""

    @abstractmethod
    async def parse_page(self, html: str, url: str) -> RawItem | None:
        """تبدیل HTML به RawItem؛ در صورت عدم تطبیق None."""

    async def run(self, product: str | None = None) -> dict[str, Any]:
        from app.scrapers.ingest import ingest_item

        urls = await self.fetch_index()
        if product:
            urls = [url for url in urls if product in url]

        ok = failed = 0
        for url in urls:
            try:
                html = await self.fetch(url)
                item = await self.parse_page(html, url)
                if item is not None:
                    await ingest_item(self.source_slug, item)
                    ok += 1
            except Exception:  # a single page failure must not break the whole run
                failed += 1
        return {"source": self.source_slug, "pages": len(urls), "ok": ok, "failed": failed}

    async def fetch(self, url: str) -> str:
        from app.scrapers.http import get_cached

        return await get_cached(url, self.rate_limit_seconds)
