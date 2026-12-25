import threading
import time
from collections import defaultdict, deque

from fastapi import Request

from app.config import get_settings
from app.errors import RateLimitExceededError


class SlidingWindowRateLimiter:
    def __init__(self) -> None:
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def check(self, key: str, limit: int, window_seconds: int = 60) -> None:
        now = time.monotonic()
        cutoff = now - window_seconds
        with self._lock:
            bucket = self._hits[key]
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()
            if len(bucket) >= limit:
                retry_after = max(1, int(window_seconds - (now - bucket[0])) + 1)
                raise RateLimitExceededError(retry_after_seconds=retry_after)
            bucket.append(now)

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()


rate_limiter = SlidingWindowRateLimiter()


def _client_key(request: Request, scope: str) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    client_ip = forwarded.split(",")[0].strip() if forwarded else (request.client.host if request.client else "unknown")
    return f"{scope}:{client_ip}"


def limit_auth_requests(request: Request) -> None:
    settings = get_settings()
    if not settings.rate_limit_enabled:
        return
    rate_limiter.check(_client_key(request, "auth"), settings.auth_rate_limit_per_minute, 60)


def limit_checkout_requests(request: Request) -> None:
    settings = get_settings()
    if not settings.rate_limit_enabled:
        return
    rate_limiter.check(_client_key(request, "checkout"), settings.checkout_rate_limit_per_minute, 60)
