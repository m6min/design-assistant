"""Periodic health-check ping task for production deployments."""
import asyncio
import logging

import httpx

logger = logging.getLogger(__name__)


async def self_ping(url: str, interval_seconds: int = 600) -> None:
    """Ping the given health URL periodically until cancelled."""
    await asyncio.sleep(10)
    async with httpx.AsyncClient(timeout=10.0) as client:
        while True:
            try:
                response = await client.get(url)
                logger.info("Self-ping %s -> %s", url, response.status_code)
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                logger.warning("Self-ping failed: %r", exc)
            await asyncio.sleep(interval_seconds)
