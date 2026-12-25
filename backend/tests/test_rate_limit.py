from datetime import timedelta
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.core.rate_limit import DailyLimiter, RateLimiter, extract_client_ip


def test_rate_limiter_blocks_after_limit() -> None:
    rl = RateLimiter(max_requests=2, window_seconds=60)
    rl.check("1.2.3.4")
    rl.check("1.2.3.4")
    with pytest.raises(HTTPException) as exc:
        rl.check("1.2.3.4")
    assert exc.value.status_code == 429


def test_rate_limiter_tracks_ips_independently() -> None:
    rl = RateLimiter(max_requests=1, window_seconds=60)
    rl.check("1.1.1.1")
    rl.check("2.2.2.2")  # different IP should not be blocked


def test_extract_client_ip_prefers_forwarded_for() -> None:
    req = SimpleNamespace(
        headers={"x-forwarded-for": "203.0.113.5, 10.0.0.1"},
        client=SimpleNamespace(host="127.0.0.1"),
    )
    assert extract_client_ip(req) == "203.0.113.5"  # type: ignore[arg-type]


def test_extract_client_ip_falls_back_to_direct_host() -> None:
    req = SimpleNamespace(headers={}, client=SimpleNamespace(host="198.51.100.2"))
    assert extract_client_ip(req) == "198.51.100.2"  # type: ignore[arg-type]


def test_daily_limiter_blocks_after_limit() -> None:
    dl = DailyLimiter(max_per_day=2)
    dl.check()
    dl.check()
    with pytest.raises(HTTPException) as exc:
        dl.check()
    assert exc.value.status_code == 429


def test_daily_limiter_resets_on_new_day() -> None:
    dl = DailyLimiter(max_per_day=1)
    dl.check()
    dl.day = dl.day - timedelta(days=1)  # simulate yesterday
    dl.check()  # should reset and succeed without raising
