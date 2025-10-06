import json
import logging
from collections.abc import AsyncIterator

import feedparser

from ..core.http import fetch_text
from .base import ParsedItem

log = logging.getLogger(__name__)

API_TPL = (
    "https://export.arxiv.org/api/query?"
    "search_query=cat:{cat}&sortBy=submittedDate&sortOrder=descending&start=0&max_results=50"
)
RSS_TPL = "https://export.arxiv.org/rss/{cat}"


class ArxivRSS:
    name = "arxiv"

    def __init__(self, categories: list[str] | None = None):
        self.categories = categories or ["cs.CL", "cs.LG", "cs.AI", "stat.ML"]

    async def run(self) -> AsyncIterator[ParsedItem]:
        for cat in self.categories:
            # 1) RSS
            rss_text = await fetch_text(RSS_TPL.format(cat=cat))
            feed = feedparser.parse(rss_text)
            entries = list(getattr(feed, "entries", []) or [])

            # 2) Fallback: API (Atom), если RSS пустой
            if not entries:
                log.warning("arXiv RSS empty for %s, trying API…", cat)
                api_text = await fetch_text(API_TPL.format(cat=cat))
                feed = feedparser.parse(api_text)
                entries = list(getattr(feed, "entries", []) or [])
                if not entries:
                    log.warning("arXiv API also returned no entries for %s", cat)
                    continue

            for e in entries:
                authors = [a.get("name") for a in e.get("authors", [])] if e.get("authors") else []
                yield ParsedItem(
                    source=self.name,
                    source_id=e.get("id") or e.get("link"),
                    title=(e.get("title") or "").strip(),
                    url=e.get("link"),
                    description=e.get("summary"),
                    extra_json=json.dumps({"authors": authors, "category": cat}),
                )
