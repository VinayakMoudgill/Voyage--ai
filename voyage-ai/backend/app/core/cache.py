"""
In-memory cache with TTL. Can be extended to Redis via settings.
"""
import time
from typing import Any, Callable, Optional

from app.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)

# Simple TTL cache: key -> (value, expiry_ts)
_cache: dict[str, tuple[Any, float]] = {}


def cache_get(key: str) -> Optional[Any]:
    """Return cached value if present and not expired."""
    settings = get_settings()
    if key not in _cache:
        return None
    val, expiry = _cache[key]
    if time.monotonic() > expiry:
        del _cache[key]
        return None
    return val


def cache_set(key: str, value: Any, ttl_seconds: Optional[int] = None) -> None:
    """Store value with optional TTL (default from settings)."""
    settings = get_settings()
    ttl = ttl_seconds if ttl_seconds is not None else settings.cache_ttl_seconds
    _cache[key] = (value, time.monotonic() + ttl)


def cache_invalidate(key: Optional[str] = None) -> None:
    """Invalidate one key or entire cache if key is None."""
    global _cache
    if key is None:
        _cache = {}
        logger.info("Cache invalidated entirely")
    elif key in _cache:
        del _cache[key]


def cached(key_prefix: str, ttl_seconds: Optional[int] = None):
    """Decorator to cache function result by key_prefix + str(args)."""

    def decorator(fn: Callable):
        def wrapper(*args, **kwargs):
            key = key_prefix + "_" + "_".join(str(a) for a in args) + "_" + "_".join(f"{k}={v}" for k, v in sorted(kwargs.items()))
            hit = cache_get(key)
            if hit is not None:
                return hit
            result = fn(*args, **kwargs)
            cache_set(key, result, ttl_seconds)
            return result

        return wrapper

    return decorator
