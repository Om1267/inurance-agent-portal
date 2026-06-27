"""
Structured logging utility for the Enterprise Insurance Management System.
Generates: application.log, error.log, access.log
"""
import logging
import logging.handlers
import os
import sys
from datetime import datetime


def setup_logger(log_dir: str = "logs", log_level: str = "DEBUG") -> logging.Logger:
    """Configure and return the application logger."""
    os.makedirs(log_dir, exist_ok=True)

    level = getattr(logging, log_level.upper(), logging.DEBUG)

    # --- Formatters ---
    detailed_formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s:%(lineno)d | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    simple_formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # --- Root Logger ---
    logger = logging.getLogger("insurance")
    logger.setLevel(level)
    logger.handlers.clear()

    # --- Console Handler ---
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(simple_formatter)
    logger.addHandler(console_handler)

    # --- Application Log (all levels, rotating daily) ---
    app_handler = logging.handlers.TimedRotatingFileHandler(
        filename=os.path.join(log_dir, "application.log"),
        when="midnight",
        interval=1,
        backupCount=30,
        encoding="utf-8",
    )
    app_handler.setLevel(level)
    app_handler.setFormatter(detailed_formatter)
    logger.addHandler(app_handler)

    # --- Error Log (ERROR and above only) ---
    error_handler = logging.handlers.TimedRotatingFileHandler(
        filename=os.path.join(log_dir, "error.log"),
        when="midnight",
        interval=1,
        backupCount=60,
        encoding="utf-8",
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(detailed_formatter)
    logger.addHandler(error_handler)

    return logger


def get_logger(name: str = "insurance") -> logging.Logger:
    """Get a child logger."""
    return logging.getLogger(name)


# Initialize on import
_app_logger = setup_logger(
    log_dir=os.getenv("LOG_DIR", "logs"),
    log_level=os.getenv("LOG_LEVEL", "DEBUG"),
)
