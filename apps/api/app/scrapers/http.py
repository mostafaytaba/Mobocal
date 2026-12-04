import asyncio
import random

import httpx

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36 MobocalBot/0.1"
)

_client: httpx.AsyncClient | None = None
_lock = asyncio.Lock()
_last_request = 0.0


def get_client() -> httpx.AsyncClient:
    global _client
    if _client is None:
        _client = httpx.AsyncClient(
            headers={"User-Agent": USER_AGENT},
            timeout=30.0,
            follow_redirects=True,
        )
    return _client


async def get_cached(url: str, delay_range: tuple[float, float] = (2.0, 5.0)) -> str:
    """درخواست آرام با فاصله تصادفی تا منبع بلاک نشود."""
    global _last_request
    async with _lock:
        now = asyncio.get_event_loop().time()
        wait = _last_request + random.uniform(*delay_range) - now
        if wait > 0:
            await asyncio.sleep(wait)
        response = await get_client().get(url)
        _last_request = asyncio.get_event_loop().time()
    response.raise_for_status()
    return response.text
