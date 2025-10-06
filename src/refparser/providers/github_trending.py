import json
import logging
from collections.abc import AsyncIterator

from selectolax.parser import HTMLParser

from ..core.http import fetch_text
from .base import ParsedItem

log = logging.getLogger(__name__)

PERIODS = ("daily", "weekly", "monthly")


class GitHubTrending:
    name = "github"

    async def run(self) -> AsyncIterator[ParsedItem]:
        for period in PERIODS:
            url = f"https://github.com/trending?since={period}"
            html = await fetch_text(url)
            tree = HTMLParser(html)

            for article in tree.css("article.Box-row"):
                a = article.css_first("h2 a")
                if not a:
                    continue
                href = (a.attributes.get("href") or "").strip("/")
                title = a.text(separator=" ", strip=True)

                desc_node = article.css_first("p")
                desc = desc_node.text(strip=True) if desc_node else None

                lang_node = article.css_first('[itemprop="programmingLanguage"]')
                lang = lang_node.text(strip=True) if lang_node else None

                star_node = article.css_first("a.Link--muted[href$='/stargazers']")
                stars = star_node.text(strip=True).replace(",", "") if star_node else None

                yield ParsedItem(
                    source=self.name,
                    source_id=f"{href}@{period}",
                    title=title,
                    url=f"https://github.com/{href}",
                    description=desc,
                    extra_json=json.dumps({"period": period, "language": lang, "stars": stars}),
                )
