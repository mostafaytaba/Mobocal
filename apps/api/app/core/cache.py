import json
import logging
from typing import Any

import redis.asyncio as redis

from app.core.config import get_settings

logger = logging.getLogger(__name__)

_client: redis.Redis | None = None


def get_redis() -> redis.Redis:
    global _client
    if _client is None:
        _client = redis.from_url(
            get_settings().redis_url,
            encoding="utf-8",
            decode_responses=True,
            socket_connect_timeout=2,
            socket_timeout=2,
        )
    return _client


async def cache_get(key: str) -> Any | None:
    try:
        raw = await get_redis().get(key)
    except Exception as exc:  # cache must never break the main path
        logger.debug("cache get failed: %s", exc)
        return None
    return json.loads(raw) if raw else None


async def cache_set(key: str, value: Any, ttl: int | None = None) -> None:
    try:
        await get_redis().set(
            key,
            json.dumps(value, ensure_ascii=False, default=str),
            ex=ttl if ttl is not None else get_settings().cache_ttl_seconds,
        )
    except Exception as exc:
        logger.debug("cache set failed: %s", exc)


async def cache_delete_pattern(pattern: str) -> None:
    try:
        client = get_redis()
        async for key in client.scan_iter(match=pattern, count=500):
            await client.delete(key)
    except Exception as exc:
        logger.debug("cache delete failed: %s", exc)


async def cache_ping() -> bool:
    try:
        return bool(await get_redis().ping())
    except Exception:
        return False
