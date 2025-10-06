import logging
from collections.abc import Iterable

from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.ext.asyncio import AsyncSession

from ..providers.base import ParsedItem
from ..storage.models import Item

log = logging.getLogger(__name__)


async def upsert_items(session: AsyncSession, items: Iterable[ParsedItem]) -> int:
    count = 0
    for it in items:
        stmt = (
            insert(Item)
            .values(
                source=it["source"],
                source_id=it["source_id"],
                title=it["title"],
                url=it["url"],
                description=it.get("description"),
                extra_json=it.get("extra_json"),
            )
            .on_conflict_do_update(
                index_elements=[Item.source, Item.source_id],
                set_={
                    "title": it["title"],
                    "url": it["url"],
                    "description": it.get("description"),
                    "extra_json": it.get("extra_json"),
                },
            )
        )
        await session.execute(stmt)
        count += 1
    return count
