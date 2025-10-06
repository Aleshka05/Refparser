import logging
from typing import Literal

from rich.logging import RichHandler

LogLevel = Literal["CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG", "NOTSET"]


def setup_logging(level: LogLevel = "INFO") -> None:
    """Красивые цветные логи в консоль."""
    logging.basicConfig(
        level=getattr(logging, level, logging.INFO),
        format="%(message)s",
        datefmt="[%X]",
        handlers=[RichHandler(rich_tracebacks=True, markup=True)],
    )
