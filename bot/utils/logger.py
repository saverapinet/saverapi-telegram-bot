"""Loguru asosida logger sozlash."""
from __future__ import annotations

import sys
from pathlib import Path

from loguru import logger

from bot.config import BASE_DIR, settings


def setup_logger() -> None:
    logger.remove()
    logger.add(
        sys.stdout,
        level=settings.log_level,
        format=(
            "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
            "{message}"
        ),
        backtrace=True,
        diagnose=False,
    )

    log_dir: Path = BASE_DIR / "logs"
    log_dir.mkdir(exist_ok=True)
    logger.add(
        log_dir / "bot.log",
        level=settings.log_level,
        rotation="20 MB",
        retention="14 days",
        compression="zip",
        encoding="utf-8",
        enqueue=True,
    )
    logger.add(
        log_dir / "errors.log",
        level="ERROR",
        rotation="20 MB",
        retention="30 days",
        compression="zip",
        encoding="utf-8",
        enqueue=True,
    )
