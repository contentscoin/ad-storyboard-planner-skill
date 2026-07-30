#!/usr/bin/env python3
"""Build strict storyboard tasks and normalize JSON responses.

Thin CLI shim over ``storyboard_kit``. The public names below are re-exported for
backward compatibility with existing callers.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from storyboard_kit.contract import BEATS, NEGATIVE, normalize_contract
from storyboard_kit.errors import ContractError, UsageError
from storyboard_kit.tasks import SCHEMA_REQUIREMENTS, build_task, extract_json, read_json, write_text

__all__ = [
    "BEATS",
    "NEGATIVE",
    "SCHEMA_REQUIREMENTS",
    "ContractError",
    "UsageError",
    "build_task",
    "extract_json",
    "normalize_contract",
    "read_json",
    "write_text",
]


def cmd_build_task(args: argparse.Namespace) -> int:
    brief = read_json(args.brief)
    write_text(args.output, build_task(brief))
    return 0


def cmd_normalize_response(args: argparse.Namespace) -> int:
    try:
        response = args.response.read_text(encoding="utf-8-sig")
        data = extract_json(response)
        normalized = normalize_contract(data)
    except (OSError, ContractError) as exc:
        print("error: {}".format(exc), file=sys.stderr)
        return 1
    write_text(args.output, json.dumps(normalized, ensure_ascii=False, indent=2) + "\n")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    try:
        normalized = normalize_contract(read_json(args.contract))
    except ContractError as exc:
        print("error: {}".format(exc), file=sys.stderr)
        return 1
    write_text(args.output, json.dumps(normalized, ensure_ascii=False, indent=2) + "\n")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Strict JSON wrapper for ad storyboard contracts.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    build = subparsers.add_parser("build-task", help="Create a strict OpenCrab task from a brief JSON file.")
    build.add_argument("brief", type=Path)
    build.add_argument("--output", "-o", type=Path)
    build.set_defaults(func=cmd_build_task)

    normalize = subparsers.add_parser("normalize-response", help="Extract and normalize JSON from a model response.")
    normalize.add_argument("response", type=Path)
    normalize.add_argument("--output", "-o", type=Path)
    normalize.set_defaults(func=cmd_normalize_response)

    validate = subparsers.add_parser("validate", help="Validate and normalize a contract JSON file.")
    validate.add_argument("contract", type=Path)
    validate.add_argument("--output", "-o", type=Path)
    validate.set_defaults(func=cmd_validate)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
