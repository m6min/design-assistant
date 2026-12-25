"""Simple in-memory sliding-window rate limiter (no Redis needed for MVP)."""
import time
from collections import defaultdict
from datetime import UTC, datetime

from fastapi import HTTPException, Request

from app.core.config import get_settings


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
        self._hits[key].append(now)

class DailyLimiter:
    """Create a daily limit to protect API quota"""
    def __init__(self, max_per_day: int) -> None:
        self.limit: int = max_per_day
        self._counter: int = 0
        self.day = datetime.now(UTC).date()

    def check(self) -> None:
        get_today = datetime.now(UTC).date()
        if get_today != self.day:
            self._counter = 0
            self.day = get_today
        if self._counter >= self.limit:
            raise HTTPException(status_code=429,
                        detail="Daily demo limit reached. Try again tomorrow.")
        else:
            self._counter += 1

def extract_client_ip(request: Request) -> str:
    """Resolve client IP behind reverse proxies (Nginx, Render, Railway) or direct connections."""
    forwarded = request.headers.get("x-forwarded-for", "")
    if forwarded:
        first_ip = forwarded.split(",", 1)[0].strip()
        if first_ip:
            return first_ip
    return request.client.host if request.client else "unknown"


limiter = RateLimiter(max_requests=5, window_seconds=60)
daily_limiter = DailyLimiter(max_per_day = get_settings().daily_request_limit)

def rate_limit(request: Request) -> None:
    limiter.check(extract_client_ip(request))
    daily_limiter.check()
