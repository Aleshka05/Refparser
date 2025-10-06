import asyncio
import os

from refparser.settings import settings
from refparser.storage.db import init_db


def test_init_db_creates_file() -> None:
    db_path = settings.db_url.replace("sqlite+aiosqlite:///", "")
    if os.path.exists(db_path):
        os.remove(db_path)

    asyncio.run(init_db())

    assert os.path.exists(db_path), "SQLite файл БД не создан"
