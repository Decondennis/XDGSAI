from __future__ import annotations

import logging
import logging.config
from pathlib import Path

import yaml

from app.core.config import settings


def configure_logging() -> None:
    config_path = Path("config/logging.yaml")
    if not config_path.exists():
        logging.basicConfig(level=settings.log_level)
        return

    with config_path.open("r", encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)

    config.setdefault("root", {})["level"] = settings.log_level
    logging.config.dictConfig(config)
