#!/usr/bin/env python3
"""Package entry point for the ``ad-storyboard-normalize`` console script.

This module duplicates the essential main() logic from
``scripts/normalize_storyboard_contract.py`` using relative imports so it works
both as an installed package entry point and when scripts/ is on sys.path.
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

from .cli import add_common_args, configure_from_args, run_cli
from .contract import normalize_contract
from .tasks import read_json, write_text

logger = logging.getLogger("normalize_storyboard_contract")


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
