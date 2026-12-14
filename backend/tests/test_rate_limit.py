import pytest
from fastapi import HTTPException

from app.core.rate_limit import RateLimiter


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
