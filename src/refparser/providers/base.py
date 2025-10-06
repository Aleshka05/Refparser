from collections.abc import AsyncIterator
from typing import Protocol, TypedDict


class ParsedItem(TypedDict, total=False):
    source: str
    source_id: str
    title: str
    url: str
    description: str | None
    extra_json: str | None


class Provider(Protocol):
    name: str

    # В протоколе тип у async-генератора объявляется как обычный def:
    def run(self) -> AsyncIterator[ParsedItem]: ...
