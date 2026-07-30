"""Logging configuration for the CLI scripts.

Logs always go to **stderr** so that stdout stays reserved for contract JSON and
piping keeps working.
"""

from __future__ import annotations

import json
import logging
import sys


class JsonLogFormatter(logging.Formatter):
    """Emit one compact JSON object per log record."""

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def configure_logging(verbosity: int = 0, quiet: bool = False, log_format: str = "text") -> None:
    """Install a single stderr handler on the root logger.

    ``verbosity`` 0 shows warnings, 1 shows info, 2+ shows debug. ``quiet`` wins
    over ``verbosity`` and shows critical records only.
    """
    if quiet:
        level = logging.CRITICAL
    elif verbosity >= 2:
        level = logging.DEBUG
    elif verbosity == 1:
        level = logging.INFO
    else:
        level = logging.WARNING

    handler = logging.StreamHandler(stream=sys.stderr)
    if log_format == "json":
        handler.setFormatter(JsonLogFormatter())
    else:
        handler.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))

    root = logging.getLogger()
    for existing in list(root.handlers):
        root.removeHandler(existing)
    root.addHandler(handler)
    root.setLevel(level)
