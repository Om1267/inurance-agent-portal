"""
Redis-backed cache service with in-memory fallback.
"""
import json
import os
from typing import Any, Optional
from functools import wraps
from utils.logger import get_logger

logger = get_logger("insurance.services.cache")

_redis = None
_memory_cache: dict = {}


def _get_redis():
    global _redis
    if _redis is None:
        try:
            import redis
            url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
            _redis = redis.from_url(url, decode_responses=True, socket_connect_timeout=2)
            _redis.ping()
            logger.info("Redis cache connected")
        except Exception as e:
            logger.warning(f"Redis unavailable, using in-memory cache: {e}")
            _redis = None
    return _redis


def cache_get(key: str) -> Optional[Any]:
    r = _get_redis()
    if r:
        try:
            val = r.get(key)
            return json.loads(val) if val else None
        except Exception:
            pass
    return _memory_cache.get(key)


def cache_set(key: str, value: Any, timeout: int = 300) -> bool:
    r = _get_redis()
    serialized = json.dumps(value, default=str)
    if r:
        try:
            r.setex(key, timeout, serialized)
            return True
        except Exception:
            pass
    import time
    _memory_cache[key] = value
    return True


def cache_delete(key: str) -> bool:
    r = _get_redis()
    if r:
        try:
            r.delete(key)
        except Exception:
            pass
    _memory_cache.pop(key, None)
    return True


def cache_delete_pattern(pattern: str) -> int:
    """Delete all keys matching a pattern (Redis only)."""
    r = _get_redis()
    count = 0
    if r:
        try:
            keys = r.keys(pattern)
            if keys:
                count = r.delete(*keys)
        except Exception:
            pass
    # Memory cache: delete matching keys
    to_del = [k for k in _memory_cache if pattern.replace("*", "") in k]
    for k in to_del:
        del _memory_cache[k]
        count += 1
    return count


def cached(key_prefix: str, timeout: int = 300):
    """Decorator to cache function results."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            key = f"{key_prefix}:{':'.join(str(a) for a in args)}"
            result = cache_get(key)
            if result is not None:
                return result
            result = func(*args, **kwargs)
            cache_set(key, result, timeout)
            return result
        return wrapper
    return decorator
