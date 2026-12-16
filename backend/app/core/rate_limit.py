"""Simple in-memory sliding-window rate limiter (no Redis needed for MVP)."""
import time
from collections import defaultdict

from fastapi import HTTPException, Request


class RateLimiter:
    def __init__(self, max_requests: int = 5, window_seconds: int = 60) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._hits: dict[str, list[float]] = defaultdict(list)

    def check(self, key: str) -> None:
        now = time.monotonic()
        self._hits[key] = [t for t in self._hits[key] if now - t < self.window_seconds]

        if len(self._hits[key]) >= self.max_requests:
            raise HTTPException(
                status_code=429,
                detail="Too many requests. Try again shortly.",
            )
        else:
            self._hits[key].append(now)


limiter = RateLimiter(max_requests=5, window_seconds=60)


def rate_limit(request: Request) -> None:
    ip = request.client.host if request.client else "unknown"
    limiter.check(ip)
