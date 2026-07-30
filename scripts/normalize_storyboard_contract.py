#!/usr/bin/env python3
"""Validate and normalize an ad storyboard contract JSON file.

Thin CLI shim over ``storyboard_kit``. Contract JSON goes to stdout; all logs go
to stderr, so the output stays pipeable.

Exit codes:

* ``0`` success
* ``1`` contract or validation failure
* ``2`` CLI usage error
* ``3`` I/O error
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

from storyboard_kit.cli import add_common_args, configure_from_args, run_cli
from storyboard_kit.coerce import as_dict, ensure_int, ensure_str
from storyboard_kit.contract import BEATS, NEGATIVE, normalize_contract, normalize_prompt_blocks
from storyboard_kit.errors import ContractError, UsageError
from storyboard_kit.tasks import read_json, write_text

logger = logging.getLogger("normalize_storyboard_contract")

__all__ = [
    "BEATS",
    "NEGATIVE",
    "ContractError",
    "UsageError",
    "as_dict",
    "ensure_int",
    "ensure_str",
    "normalize_contract",
    "normalize_prompt_blocks",
]


def cmd_normalize(args: argparse.Namespace) -> int:
    contract = read_json(args.input)
    normalized = normalize_contract(contract)
    runtime_plan = normalized.get("runtime_plan") or {}
    logger.info(
        "normalized %d beats, runtime %ss",
        len(normalized["storyboard"]),
        runtime_plan.get("runtime_sec", 30),
    )
    write_text(args.output, json.dumps(normalized, ensure_ascii=False, indent=2) + "\n")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate and normalize an ad storyboard contract JSON file.")
    parser.add_argument("input", type=Path)
    add_common_args(parser)
    args = parser.parse_args()
    configure_from_args(args)
    return run_cli(cmd_normalize, args)


if __name__ == "__main__":
    raise SystemExit(main())
