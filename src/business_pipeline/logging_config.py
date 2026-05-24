from __future__ import annotations

import logging
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path


def setup_logging(logs_dir: Path,log_file: str = "pipeline.log",level: str = "INFO",verbose: int = 0,) -> logging.Logger:
    """Configure console and file logging."""

    logs_dir.mkdir(parents=True, exist_ok=True)

    if verbose == 1:
        level = "DEBUG"
    elif verbose >= 2:
        level = "DEBUG"

    log_level = getattr(logging, level.upper(), logging.INFO)

    logger = logging.getLogger("business_pipeline")
    logger.setLevel(log_level)
    logger.handlers.clear()
    logger.propagate = False

    formatter = logging.Formatter(
        "[%(asctime)s] %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console = logging.StreamHandler()
    console.setLevel(log_level)
    console.setFormatter(formatter)

    file_handler = TimedRotatingFileHandler(
        filename=logs_dir / log_file,
        when="midnight",
        backupCount=7,
        encoding="utf-8",
    )
    file_handler.setLevel(log_level)
    file_handler.setFormatter(formatter)

    logger.addHandler(console)
    logger.addHandler(file_handler)

    return logger
