"""Server-wide error logger.

Every error goes to the log file `logs/errors.log`, one JSON object per line.
Nothing is written to stdout: with the stdio transport, stdout carries the
protocol messages. Get the logger anywhere with `get_logger()`.
"""
import datetime
import json
import logging
import traceback
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOGGER_NAME = "dacite_mcp"
# The SDK logs exceptions raised in tools and resources on loggers under this one.
SDK_LOGGER_NAME = "mcp"
LOG_DIR = Path(__file__).resolve().parents[1] / "logs"
LOG_FILE = LOG_DIR / "errors.log"

# Fields callers may pass with `extra={...}`; they are copied into the JSON line.
EXTRA_FIELDS = ("tool", "resource")


class JsonFormatter(logging.Formatter):
    """Formats a record as a single JSON line (the traceback is a field, not extra lines)."""

    def format(self, record: logging.LogRecord) -> str:
        entry = {
            "time": datetime.datetime.fromtimestamp(record.created, datetime.timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        for field in EXTRA_FIELDS:
            value = getattr(record, field, None)
            if value is not None:
                entry[field] = value
        if record.exc_info and record.exc_info[0] is not None:
            entry["exception_type"] = record.exc_info[0].__name__
            entry["traceback"] = "".join(traceback.format_exception(*record.exc_info))
        return json.dumps(entry, default=str)


def get_logger() -> logging.Logger:
    """The server's error logger. The first call attaches the log file."""
    logger = logging.getLogger(LOGGER_NAME)
    if logger.handlers:
        return logger
    logger.setLevel(logging.ERROR)
    logger.propagate = False

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    file_handler = RotatingFileHandler(
        LOG_FILE, maxBytes=5 * 1024 * 1024, backupCount=5, encoding="utf-8"
    )
    file_handler.setLevel(logging.ERROR)
    file_handler.setFormatter(JsonFormatter())

    logger.addHandler(file_handler)
    # The SDK's level and propagation stay as they are, so stderr still works.
    logging.getLogger(SDK_LOGGER_NAME).addHandler(file_handler)
    return logger
