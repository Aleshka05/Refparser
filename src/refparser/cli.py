from __future__ import annotations

import asyncio
import json
import os
import platform
import sys
from collections import defaultdict
from typing import Any, cast

import typer
from rich.console import Console
from rich.table import Table
from sqlalchemy import select

from . import __version__
from .core.pipeline import upsert_items
from .logging_setup import LogLevel, setup_logging
from .providers.arxiv_rss import ArxivRSS
from .providers.base import Provider
from .providers.github_trending import GitHubTrending
from .settings import settings
from .storage.db import Session, init_db
from .storage.models import Item

app = typer.Typer(add_completion=False, help="refparser — CLI.")
console = Console()


@app.callback()  # type: ignore[misc]
def _root(
    log_level: str = typer.Option(
        settings.log_level,
        "--log-level",
        "-l",
        help="CRITICAL|ERROR|WARNING|INFO|DEBUG",
        show_default=True,
    ),
) -> None:
    setup_logging(cast(LogLevel, log_level.upper()))


@app.command("version")  # type: ignore[misc]
def cmd_version() -> None:
    """Показать версию приложения."""
    console.print(f"[bold]refparser[/] v{__version__}")


@app.command("doctor")  # type: ignore[misc]
def cmd_doctor() -> None:
    """Проверка окружения."""
    table = Table("Параметр", "Значение")
    table.add_row("Python", sys.version.split()[0])
    table.add_row("Platform", platform.platform())
    table.add_row("App", f"refparser v{__version__}")
    table.add_row("Log level", settings.log_level)
    console.print(table)


@app.command("hello")  # type: ignore[misc]
def cmd_hello(name: str | None = typer.Argument(None)) -> None:
    """Приветствие (демо)."""
    who = name or "мир"
    console.print(f"Привет, {who}! 👋 Это [bold]refparser[/].")


@app.command("init-db")  # type: ignore[misc]
def cmd_init_db() -> None:
    """Инициализировать БД (создать таблицы)."""
    asyncio.run(init_db())
    console.print("[bold green]OK[/] База проинициализирована.")


@app.command("crawl")  # type: ignore[misc]
def cmd_crawl(
    source: list[str] = typer.Option(  # noqa: B008
        ["github", "arxiv"],
        "--source",
        "-s",
        help="Sources to crawl (repeatable): github, arxiv",
        show_default=True,
    ),
) -> None:
    asyncio.run(_crawl(source))
    console.print("[bold green]Done[/] crawl finished.")


async def _crawl(sources: list[str]) -> None:
    await init_db()
    providers: list[Provider] = []
    if "github" in sources:
        providers.append(GitHubTrending())
    if "arxiv" in sources:
        providers.append(ArxivRSS(["cs.CL", "cs.LG", "cs.AI", "stat.ML"]))

    async with Session.begin() as s:
        total = 0
        for p in providers:
            items = [it async for it in p.run()]
            total += await upsert_items(s, items)
    console.print(f"Inserted/updated: [bold]{total}[/]")


@app.command("list-items")  # type: ignore[misc]
def cmd_list_items(
    limit: int = typer.Option(20, min=1, help="Сколько показать"),
    source: str | None = typer.Option(None, help="Фильтр по источнику: github|arxiv"),
) -> None:
    """Показать свежие записи из БД."""
    asyncio.run(_list_items(limit, source))


async def _list_items(limit: int, source: str | None) -> None:
    await init_db()
    async with Session() as s:
        stmt = select(Item).order_by(Item.id.desc()).limit(limit)
        if source:
            stmt = stmt.where(Item.source == source)
        res = await s.execute(stmt)
        rows = res.scalars().all()
    table = Table("id", "source", "title", "url")
    for r in rows:
        table.add_row(str(r.id), r.source, r.title, r.url)
    console.print(table)


@app.command("export-json")  # type: ignore[misc]
def cmd_export_json(
    path: str = typer.Argument("data/latest.json", help="Main JSON with all sources."),
) -> None:
    """Export all records to JSON and also split by source."""
    asyncio.run(_export_json(path))
    console.print(f"Exported -> [bold]{path}[/]")


async def _export_json(path: str, source: str | None = None) -> None:
    import asyncio as aio

    def _write_json(p: str, payload: list[dict[str, Any]]) -> None:
        os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

    await init_db()
    async with Session() as s:
        stmt = select(Item)
        if source:
            stmt = stmt.where(Item.source == source)
        res = await s.execute(stmt)
        rows = res.scalars().all()

    data: list[dict[str, Any]] = []
    buckets: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        rec = {
            "source": r.source,
            "source_id": r.source_id,
            "title": r.title,
            "url": r.url,
            "description": r.description,
            "extra": json.loads(r.extra_json) if r.extra_json else None,
        }
        data.append(rec)
        buckets[r.source].append(rec)

    await aio.to_thread(_write_json, path, data)

    base_dir = os.path.dirname(path) or "."
    for src, items in buckets.items():
        out_path = os.path.join(base_dir, f"{src}.json")
        if not items and os.path.exists(out_path):
            continue
        await aio.to_thread(_write_json, out_path, items)
    console.print(
        f"[green]✅ Exported.[/] Summary: [bold]{path}[/], split: "
        + ", ".join(f"{s}.json" for s in buckets)
    )


@app.command("run-daily")  # type: ignore[misc]
def cmd_run_daily() -> None:
    """Запустить полный цикл: init-db → crawl → export-json."""
    asyncio.run(_run_daily())


async def _run_daily() -> None:
    console.print("[bold]Запуск дневного цикла...[/]")
    await init_db()
    async with Session.begin() as s:
        from .core.pipeline import upsert_items
        from .providers.arxiv_rss import ArxivRSS
        from .providers.github_trending import GitHubTrending

        provs: list[Provider] = [GitHubTrending(), ArxivRSS(["cs.CL", "cs.LG"])]
        total = 0
        for p in provs:
            items = [it async for it in p.run()]
            total += await upsert_items(s, items)

    await _export_json("data/latest.json", None)
    console.print(f"[green]✅ Готово![/] Собрано {total} записей и сохранено в data/latest.json.")


if __name__ == "__main__":
    app()
