# refparser

> A clean, asynchronous reference data parser with a Typer CLI, SQLite (SQLAlchemy), and built-in providers for GitHub Trending and arXiv.
> Fully typed, async, color-logged, and production-ready structure.

---

## 🚀 Features

| Feature | Description |
|----------|-------------|
| 🌀 **Async** | Fully asynchronous core using `asyncio`, `httpx`, and `SQLAlchemy[asyncio]`. |
| 💾 **SQLite ORM** | Stores parsed items with unique `(source, source_id)` pairs. |
| 🧩 **Providers** | Includes `GitHubTrending` and `ArxivRSS` (with API fallback). |
| 💬 **CLI with Typer** | Commands: `crawl`, `list-items`, `export-json`, `run-daily`. |
| 🌈 **Rich logging** | Colored structured output and concise summaries. |
| 🐋 **Docker ready** | Single `Dockerfile` for standalone runs without Python installed. |

---

## ⚙️ Quick Start (local)

```bash
# 1. Create a virtual environment
python -m venv .venv && source .venv/bin/activate

# 2. Install dependencies
pip install -e .[dev]

# 3. Run linters and tests
pre-commit install
pre-commit run --all-files
pytest -q

# 4. Explore CLI
refparser --help
