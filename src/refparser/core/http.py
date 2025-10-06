import asyncio
import logging
from typing import cast

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential_jitter

from ..settings import settings

log = logging.getLogger(__name__)
_semaphore = asyncio.Semaphore(settings.concurrency)

_client: httpx.AsyncClient | None = None


def _headers() -> dict[str, str]:
    return {
        "User-Agent": settings.user_agent,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }


async def get_client() -> httpx.AsyncClient:
    global _client
    if _client is None:
        _client = httpx.AsyncClient(
            http2=True,
            timeout=settings.timeout,
            headers=_headers(),
            follow_redirects=True,
        )
    return _client


@retry(stop=stop_after_attempt(3), wait=wait_exponential_jitter(0.5, 2.0))  # type: ignore[misc]
async def fetch_text(url: str) -> str:
    async with _semaphore:
        client = await get_client()
        log.debug("GET %s", url)
        resp = await client.get(url)
        resp.raise_for_status()
        return cast(str, resp.text)
