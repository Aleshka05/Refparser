import pytest
from _pytest.monkeypatch import MonkeyPatch

import refparser.providers.arxiv_rss as arxiv_mod
from refparser.providers.arxiv_rss import ArxivRSS

SAMPLE_RSS = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
<channel>
  <title>arXiv cs.CL</title>
  <link>https://export.arxiv.org/rss/cs.CL</link>
  <description>Sample feed</description>
  <item>
    <title>Cool NLP Paper</title>
    <link>https://arxiv.org/abs/1234.56789</link>
    <guid isPermaLink="false">tag:arxiv.org,2007:1234.56789</guid>
    <description><![CDATA[Abstract text...]]></description>
    <author>Doe, John</author>
  </item>
</channel>
</rss>
"""


@pytest.mark.asyncio  # type: ignore[misc]
async def test_arxiv_yields_items(monkeypatch: MonkeyPatch) -> None:
    async def fake_fetch_text(url: str) -> str:
        return SAMPLE_RSS

    monkeypatch.setattr(arxiv_mod, "fetch_text", fake_fetch_text)

    prov = ArxivRSS(["cs.CL"])
    items = [it async for it in prov.run()]
    assert len(items) > 0
    first = items[0]
    assert first["source"] == "arxiv"
    assert first["title"] == "Cool NLP Paper"
    assert first["url"].startswith("https://arxiv.org/")
