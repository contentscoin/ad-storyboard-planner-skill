#!/usr/bin/env python3
"""Validate and normalize an ad storyboard contract JSON file.

Thin CLI shim over ``storyboard_kit``. The public names below are re-exported for
backward compatibility with callers that did ``from normalize_storyboard_contract
import normalize_contract``.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from storyboard_kit.coerce import as_dict, ensure_int, ensure_str
from storyboard_kit.contract import BEATS, NEGATIVE, normalize_contract, normalize_prompt_blocks
from storyboard_kit.errors import ContractError, UsageError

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


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate and normalize an ad storyboard contract JSON file.")
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", "-o", type=Path)
    args = parser.parse_args()

    try:
        contract = json.loads(args.input.read_text(encoding="utf-8-sig"))
        normalized = normalize_contract(contract)
    except (OSError, json.JSONDecodeError, ContractError) as exc:
        print("error: {}".format(exc), file=sys.stderr)
        return 1

    text = json.dumps(normalized, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
