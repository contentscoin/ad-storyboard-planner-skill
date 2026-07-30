"""Shared argparse plumbing and the exit-code contract for both CLI scripts.

Exit codes:

* ``0`` success
* ``1`` contract or validation failure
* ``2`` CLI usage error (bad flags, missing configuration)
* ``3`` I/O error
"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path
from typing import Callable

from .errors import ContractError, UsageError

logger = logging.getLogger(__name__)

EXIT_OK = 0
EXIT_CONTRACT = 1
EXIT_USAGE = 2
EXIT_IO = 3


def add_common_args(parser: argparse.ArgumentParser) -> None:
    """Add the flags every subcommand shares."""
    parser.add_argument("--output", "-o", type=Path, help="Write output to this path instead of stdout.")
    parser.add_argument("--verbose", "-v", action="count", default=0, help="Increase log verbosity (repeatable).")
    parser.add_argument("--quiet", "-q", action="store_true", help="Suppress all but critical logs.")
    parser.add_argument(
        "--log-format",
        choices=["text", "json"],
        default="text",
        help="Log record format written to stderr. Contract JSON always goes to stdout.",
    )


def run_cli(func: Callable[[argparse.Namespace], int], args: argparse.Namespace) -> int:
    """Invoke a subcommand handler and map exceptions onto the exit-code contract."""
    try:
        return func(args)
    except UsageError as exc:
        logger.error("%s", exc)
        return EXIT_USAGE
    except ContractError as exc:
        logger.error("%s", exc)
        return EXIT_CONTRACT
    except OSError as exc:
        logger.error("%s", exc)
        return EXIT_IO
