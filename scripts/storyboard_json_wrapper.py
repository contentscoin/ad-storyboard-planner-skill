#!/usr/bin/env python3
"""Build strict storyboard tasks and normalize JSON responses.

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

from storyboard_kit.agent_router import requirements_from_brief, route
from storyboard_kit.cli import add_common_args, configure_from_args, run_cli
from storyboard_kit.contract import BEATS, NEGATIVE, normalize_contract
from storyboard_kit.errors import ContractError, UsageError
from storyboard_kit.harness import harness_summary, run_harness
from storyboard_kit.opencrab import build_payload, submit
from storyboard_kit.llm_backend import build_llm_prompt, submit_local
from storyboard_kit.production import production_plan_from_contract, validate_production_readiness
from storyboard_kit.series import CONTINUITY_INSTRUCTIONS, episode_briefs
from storyboard_kit.tasks import SCHEMA_REQUIREMENTS, build_task, extract_json, read_json, write_text

logger = logging.getLogger("storyboard_json_wrapper")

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


def dump(contract: dict) -> str:
    return json.dumps(contract, ensure_ascii=False, indent=2) + "\n"


def log_normalized(contract: dict) -> None:
    runtime_plan = contract.get("runtime_plan") or {}
    logger.info(
        "normalized %d beats, runtime %ss",
        len(contract.get("storyboard", [])),
        runtime_plan.get("runtime_sec", 30),
    )


def cmd_build_task(args: argparse.Namespace) -> int:
    brief = read_json(args.brief)
    write_text(args.output, build_task(brief))
    return 0


def cmd_normalize_response(args: argparse.Namespace) -> int:
    response = args.response.read_text(encoding="utf-8-sig")
    normalized = normalize_contract(extract_json(response))
    log_normalized(normalized)
    write_text(args.output, dump(normalized))
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    normalized = normalize_contract(read_json(args.contract))
    log_normalized(normalized)
    write_text(args.output, dump(normalized))
    return 0


def cmd_opencrab_payload(args: argparse.Namespace) -> int:
    brief = read_json(args.brief)
    payload = build_payload(brief, build_task(brief))
    write_text(args.output, dump(payload))
    return 0


def cmd_submit(args: argparse.Namespace) -> int:
    brief = read_json(args.brief)
    payload = build_payload(brief, build_task(brief))
    if args.dry_run:
        logger.info("dry run: no network call made")
        write_text(args.output, dump(payload))
        return 0
    response = submit(payload, endpoint=args.endpoint)
    write_text(args.output, dump(response))
    return 0


def cmd_submit_local(args: argparse.Namespace) -> int:
    brief = read_json(args.brief)
    payload = build_payload(brief, build_task(brief))
    if args.dry_run:
        logger.info("dry run: printing LLM prompt without invoking")
        prompt = build_llm_prompt(payload)
        write_text(args.output, prompt)
        return 0
    response = submit_local(payload, llm_cmd=args.llm_cmd)
    write_text(args.output, dump(response))
    return 0


def cmd_plan_series(args: argparse.Namespace) -> int:
    if args.episodes < 1:
        raise UsageError("--episodes must be at least 1, got {}".format(args.episodes))
    brief = read_json(args.brief)
    episodes = episode_briefs(brief, args.episodes)

    rendered = []
    for episode in episodes:
        series = episode["series"]
        header = "Episode {} of {} — arc role: {}\n\n".format(
            series["episode_index"], series["episode_count"], series["arc_role"]
        )
        rendered.append(header + build_task(episode) + "\n" + CONTINUITY_INSTRUCTIONS)

    if args.output:
        args.output.mkdir(parents=True, exist_ok=True)
        for index, text in enumerate(rendered, start=1):
            path = args.output / "episode_{:02d}.txt".format(index)
            path.write_text(text, encoding="utf-8")
        logger.info("wrote %d episode tasks to %s", len(rendered), args.output)
    else:
        write_text(None, "\n\n".join(rendered))
    return 0


def cmd_route_agent(args: argparse.Namespace) -> int:
    brief = read_json(args.brief)
    requirements = requirements_from_brief(brief)
    decision = route(requirements)
    write_text(args.output, dump({"requirements": requirements, "routing": decision}))
    return 0


def cmd_production_plan(args: argparse.Namespace) -> int:
    contract = normalize_contract(read_json(args.contract))
    plan = production_plan_from_contract(contract)
    write_text(args.output, dump({"stages": plan}))
    return 0


def cmd_run_harness(args: argparse.Namespace) -> int:
    brief = read_json(args.contract)
    # Normalize first so default fields are populated for validation
    try:
        brief = normalize_contract(brief)
    except ContractError:
        pass  # Run harness on the raw brief; stages will report issues
    results = run_harness(brief)
    all_passed = all(r.get("passed", False) for r in results)
    # Detect Korean for summary language
    korean = False
    intake = brief.get("intake")
    if isinstance(intake, dict):
        for value in intake.values():
            if isinstance(value, str):
                for char in value:
                    code = ord(char)
                    if 0xAC00 <= code <= 0xD7A3 or 0x1100 <= code <= 0x11FF or 0x3130 <= code <= 0x318F:
                        korean = True
                        break
                if korean:
                    break
    summary = harness_summary(results, korean=korean)
    output = {"stages": results, "summary": summary, "all_passed": all_passed}
    write_text(args.output, dump(output))
    if args.verbose:
        for result in results:
            status = "PASS" if result["passed"] else "FAIL"
            logger.info("[%s] %s: %s", status, result["stage"], result["detail"])
    if all_passed:
        return 0
    return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Strict JSON wrapper for ad storyboard contracts.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    build = subparsers.add_parser("build-task", help="Create a strict OpenCrab task from a brief JSON file.")
    build.add_argument("brief", type=Path)
    add_common_args(build)
    build.set_defaults(func=cmd_build_task)

    normalize = subparsers.add_parser("normalize-response", help="Extract and normalize JSON from a model response.")
    normalize.add_argument("response", type=Path)
    add_common_args(normalize)
    normalize.set_defaults(func=cmd_normalize_response)

    validate = subparsers.add_parser("validate", help="Validate and normalize a contract JSON file.")
    validate.add_argument("contract", type=Path)
    add_common_args(validate)
    validate.set_defaults(func=cmd_validate)

    payload = subparsers.add_parser(
        "opencrab-payload",
        help="Build the OpenCrab request payload for a brief, offline.",
    )
    payload.add_argument("brief", type=Path)
    add_common_args(payload)
    payload.set_defaults(func=cmd_opencrab_payload)

    send = subparsers.add_parser("submit", help="Submit a brief to the OpenCrab workflow (opt-in, needs credentials).")
    send.add_argument("brief", type=Path)
    send.add_argument("--endpoint", help="OpenCrab API URL. Defaults to $OPENCRAB_API_URL.")
    send.add_argument("--dry-run", action="store_true", help="Print the payload and exit without any network call.")
    add_common_args(send)
    send.set_defaults(func=cmd_submit)

    send_local = subparsers.add_parser(
        "submit-local",
        help="Submit a brief to a locally installed LLM (needs OPENCRAB_LLM_CMD or --llm-cmd).",
    )
    send_local.add_argument("brief", type=Path)
    send_local.add_argument("--llm-cmd", help="LLM command to run. Defaults to $OPENCRAB_LLM_CMD.")
    send_local.add_argument(
        "--dry-run", action="store_true", help="Print the formatted LLM prompt and exit without invoking."
    )
    add_common_args(send_local)
    send_local.set_defaults(func=cmd_submit_local)

    series = subparsers.add_parser("plan-series", help="Build one strict task per episode of a series campaign.")
    series.add_argument("brief", type=Path)
    series.add_argument("--episodes", type=int, required=True, help="Number of episodes in the campaign.")
    add_common_args(series)
    series.set_defaults(func=cmd_plan_series)

    router = subparsers.add_parser("route-agent", help="Choose the agent best suited to a brief.")
    router.add_argument("brief", type=Path)
    add_common_args(router)
    router.set_defaults(func=cmd_route_agent)

    prod = subparsers.add_parser("production-plan", help="Generate a structured production plan from a contract.")
    prod.add_argument("contract", type=Path)
    add_common_args(prod)
    prod.set_defaults(func=cmd_production_plan)

    harness = subparsers.add_parser("run-harness", help="Run the full planning harness on a brief/contract.")
    harness.add_argument("contract", type=Path)
    add_common_args(harness)
    harness.set_defaults(func=cmd_run_harness)

    return parser


def main() -> int:
    args = build_parser().parse_args()
    configure_from_args(args)
    return run_cli(args.func, args)


if __name__ == "__main__":
    raise SystemExit(main())
