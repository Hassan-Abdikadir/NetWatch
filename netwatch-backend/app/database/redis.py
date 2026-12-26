import time
from typing import Any, Dict, Optional

try:
    import redis.asyncio as aioredis
except ImportError:
    aioredis = None

from app.config import settings


class InMemoryCache:
    """Graceful fallback cache when Redis is unavailable in local dev."""

    def __init__(self):
        self._store: Dict[str, tuple[Any, Optional[float]]] = {}

    async def get(self, key: str) -> Optional[str]:
        item = self._store.get(key)
        if not item:
            return None
        val, exp = item
        if exp and time.time() > exp:
            self._store.pop(key, None)
            return None
        return val

    async def set(self, key: str, value: str, ex: Optional[int] = None) -> None:
        exp = time.time() + ex if ex else None
        self._store[key] = (value, exp)

    async def delete(self, key: str) -> None:
        self._store.pop(key, None)

    async def ping(self) -> bool:
        return True


_fallback_cache = InMemoryCache()
_redis_client = None


async def get_redis():
    """Return Redis async client, falling back to InMemoryCache if Redis is unreachable."""
    global _redis_client
    if aioredis is None:
        return _fallback_cache
    if _redis_client is None:
        try:
            client = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
            await client.ping()
            _redis_client = client
        except Exception:
            return _fallback_cache
    return _redis_client
