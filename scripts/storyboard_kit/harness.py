"""Pipeline orchestrator for the full storyboard planning workflow.

Chains all planning stages sequentially with per-stage validation and
reporting. Each stage produces a result dict indicating pass/fail status
with detail messages.

The harness never stops at the first failure: it runs every stage and
reports all issues so the author can fix them in one pass.
"""

from __future__ import annotations

import copy
import logging
from typing import Any, Dict, List, Optional, Tuple

from .contract import normalize_contract
from .errors import ContractError
from .patterns import check_pattern_fit, get_pattern

logger = logging.getLogger(__name__)

HARNESS_STAGES: Tuple[str, ...] = (
    "intake_parse",
    "pattern_validation",
    "beat_generation",
    "normalization",
    "quality_gate_check",
    "production_handoff",
)

_REQUIRED_INTAKE_FIELDS = (
    "product",
    "category",
    "audience",
    "platform",
    "runtime_sec",
    "desired_joy",
)

_QUALITY_GATE_MINIMUMS: Dict[str, int] = {
    "product_clarity": 4,
    "brand_linkage": 4,
    "attention": 3,
    "action_clarity": 3,
}

_QUALITY_GATE_PASS_FIELDS = ("claim_safety", "reference_distance")

_PROMPT_BLOCK_KEYS: Dict[str, Tuple[str, ...]] = {
    "image_prompt_block": ("subject", "context", "composition", "lighting", "mood"),
    "video_prompt_block": ("subject_motion", "camera_motion", "continuity", "duration_sec"),
    "edit_decision": ("cut_in", "cut_out", "rhythm", "why_this_shot_next"),
}


def _make_result(stage: str, passed: bool, detail: str, warnings: Optional[List[str]] = None) -> Dict[str, Any]:
    """Build a single stage result dict."""
    return {
        "stage": stage,
        "passed": passed,
        "detail": detail,
        "warnings": warnings if warnings is not None else [],
    }


def _looks_korean(value: object) -> bool:
    """True when a string contains any Hangul syllable or Jamo codepoint."""
    if not isinstance(value, str):
        return False
    for char in value:
        code = ord(char)
        if 0xAC00 <= code <= 0xD7A3 or 0x1100 <= code <= 0x11FF or 0x3130 <= code <= 0x318F:
            return True
    return False


def _brief_is_korean(brief: Dict[str, Any]) -> bool:
    """Detect Korean content in brief intake or language field."""
    language = brief.get("language")
    if language in ("ko", "kr", "korean"):
        return True
    intake = brief.get("intake")
    if isinstance(intake, dict):
        for value in intake.values():
            if _looks_korean(value):
                return True
    return False


def _stage_intake_parse(brief: Dict[str, Any]) -> Dict[str, Any]:
    """Validate that the brief has required intake fields."""
    intake = brief.get("intake")
    if not isinstance(intake, dict):
        return _make_result(
            "intake_parse",
            False,
            "intake block is missing or not an object",
        )
    # An empty intake is a valid skeleton state (pre-briefing)
    if not any(intake.get(field) for field in _REQUIRED_INTAKE_FIELDS):
        return _make_result(
            "intake_parse",
            True,
            "intake block is empty (skeleton contract); populate before generation",
            ["no intake fields populated yet"],
        )
    missing = [field for field in _REQUIRED_INTAKE_FIELDS if not intake.get(field)]
    if missing:
        return _make_result(
            "intake_parse",
            False,
            "missing required intake fields: {}".format(", ".join(missing)),
        )
    warnings: List[str] = []
    if not intake.get("one_promise"):
        warnings.append("intake.one_promise is empty; consider adding a single promise")
    return _make_result("intake_parse", True, "all required intake fields present", warnings)


def _stage_pattern_validation(brief: Dict[str, Any]) -> Dict[str, Any]:
    """Check selected_pattern.primary against the pattern registry."""
    selected = brief.get("selected_pattern")
    if not isinstance(selected, dict):
        return _make_result(
            "pattern_validation",
            False,
            "selected_pattern block is missing or not an object",
        )
    primary = selected.get("primary")
    if not primary:
        # No pattern selected yet is a valid skeleton state
        return _make_result(
            "pattern_validation",
            True,
            "no pattern selected yet (skeleton contract)",
            ["selected_pattern.primary is empty; select a pattern before generation"],
        )
    warnings: List[str] = []
    try:
        intake = brief.get("intake") if isinstance(brief.get("intake"), dict) else {}
        fit_notes = check_pattern_fit(
            primary,
            platform=intake.get("platform"),
            runtime_sec=intake.get("runtime_sec") if isinstance(intake.get("runtime_sec"), int) else None,
        )
        warnings.extend(fit_notes)
    except ContractError as exc:
        return _make_result(
            "pattern_validation",
            False,
            "pattern registry error: {}".format(exc),
        )

    pattern = get_pattern(primary)
    if pattern is None:
        return _make_result(
            "pattern_validation",
            False,
            "pattern {!r} not found in registry".format(primary),
            warnings,
        )
    return _make_result("pattern_validation", True, "pattern {!r} validated".format(primary), warnings)


def _stage_beat_generation(brief: Dict[str, Any]) -> Dict[str, Any]:
    """Verify the storyboard has exactly 6 beats in the correct order."""
    storyboard = brief.get("storyboard")
    if not isinstance(storyboard, list):
        return _make_result(
            "beat_generation",
            False,
            "storyboard is missing or not a list",
        )
    if len(storyboard) != 6:
        return _make_result(
            "beat_generation",
            False,
            "storyboard must contain exactly 6 beats, found {}".format(len(storyboard)),
        )
    expected_order = ("hook", "tension", "product_reveal", "demo_proof", "joy_payoff", "cta_memory_frame")
    actual_order = tuple(beat.get("beat", "") for beat in storyboard if isinstance(beat, dict))
    warnings: List[str] = []
    if actual_order != expected_order:
        warnings.append(
            "beat order does not match canonical sequence; expected {} got {}".format(
                list(expected_order), list(actual_order)
            )
        )
    return _make_result("beat_generation", True, "6 beats present", warnings)


def _stage_normalization(brief: Dict[str, Any]) -> Dict[str, Any]:
    """Run normalize_contract and confirm it succeeds."""
    try:
        contract_copy = copy.deepcopy(brief)
        normalize_contract(contract_copy)
    except ContractError as exc:
        return _make_result(
            "normalization",
            False,
            "normalize_contract failed: {}".format(exc),
        )
    except Exception as exc:
        return _make_result(
            "normalization",
            False,
            "unexpected error during normalization: {}".format(exc),
        )
    return _make_result("normalization", True, "contract normalized successfully")


def _stage_quality_gate_check(brief: Dict[str, Any]) -> Dict[str, Any]:
    """Validate quality_gates meet minimums."""
    gates = brief.get("quality_gates")
    if not isinstance(gates, dict):
        return _make_result(
            "quality_gate_check",
            True,
            "no quality_gates block present; skipped (will be populated after generation)",
            ["quality_gates block is absent"],
        )
    failures: List[str] = []
    warnings: List[str] = []
    for field, minimum in _QUALITY_GATE_MINIMUMS.items():
        value = gates.get(field)
        if value is None:
            warnings.append("{} not set".format(field))
            continue
        if not isinstance(value, int):
            try:
                value = int(value)
            except (ValueError, TypeError):
                failures.append("{} is not a valid integer".format(field))
                continue
        if value < minimum:
            failures.append("{} is {} (minimum {})".format(field, value, minimum))

    for field in _QUALITY_GATE_PASS_FIELDS:
        value = gates.get(field)
        if value is None:
            warnings.append("{} not set".format(field))
            continue
        if value != "pass":
            failures.append("{} is {!r} (must be 'pass')".format(field, value))

    if failures:
        return _make_result(
            "quality_gate_check",
            False,
            "quality gate failures: {}".format("; ".join(failures)),
            warnings,
        )
    return _make_result("quality_gate_check", True, "all quality gates pass", warnings)


def _stage_production_handoff(brief: Dict[str, Any]) -> Dict[str, Any]:
    """Check all prompt blocks are objects with required keys."""
    storyboard = brief.get("storyboard")
    if not isinstance(storyboard, list):
        return _make_result(
            "production_handoff",
            False,
            "storyboard is missing or not a list",
        )
    failures: List[str] = []
    for index, beat in enumerate(storyboard):
        if not isinstance(beat, dict):
            failures.append("beat[{}] is not an object".format(index))
            continue
        for block_name, required_keys in _PROMPT_BLOCK_KEYS.items():
            block = beat.get(block_name)
            if isinstance(block, str):
                failures.append(
                    "beat[{}].{} is a string (must be an object)".format(index, block_name)
                )
            elif not isinstance(block, dict):
                failures.append(
                    "beat[{}].{} is missing or not an object".format(index, block_name)
                )
            else:
                missing_keys = [key for key in required_keys if key not in block]
                if missing_keys:
                    failures.append(
                        "beat[{}].{} is missing keys: {}".format(
                            index, block_name, ", ".join(missing_keys)
                        )
                    )

    if failures:
        return _make_result(
            "production_handoff",
            False,
            "production handoff issues: {}".format("; ".join(failures)),
            [],
        )
    return _make_result("production_handoff", True, "all prompt blocks are valid objects")


_STAGE_RUNNERS = {
    "intake_parse": _stage_intake_parse,
    "pattern_validation": _stage_pattern_validation,
    "beat_generation": _stage_beat_generation,
    "normalization": _stage_normalization,
    "quality_gate_check": _stage_quality_gate_check,
    "production_handoff": _stage_production_handoff,
}


def run_harness(brief: Dict[str, Any], options: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    """Run all harness stages sequentially on the given brief/contract.

    Each stage produces a result dict. Failures are recorded but do not
    stop execution; all stages are always attempted so the caller sees
    the full picture.

    Returns a list of result dicts, one per stage.
    """
    results: List[Dict[str, Any]] = []
    for stage in HARNESS_STAGES:
        runner = _STAGE_RUNNERS[stage]
        result = runner(brief)
        results.append(result)
        if result["passed"]:
            logger.info("stage %s: PASS", stage)
        else:
            logger.warning("stage %s: FAIL - %s", stage, result["detail"])
    return results


def harness_summary(results: List[Dict[str, Any]], korean: bool = False) -> str:
    """Produce a human-readable summary of harness results.

    When ``korean`` is True, produces Korean text.
    """
    lines: List[str] = []
    if korean:
        lines.append("=== 하네스 검증 결과 ===")
    else:
        lines.append("=== Harness Validation Results ===")

    for result in results:
        stage = result.get("stage", "unknown")
        passed = result.get("passed", False)
        detail = result.get("detail", "")
        warnings = result.get("warnings", [])

        if korean:
            status = "통과" if passed else "실패"
            lines.append("  [{}] {}: {}".format(status, stage, detail))
            for warning in warnings:
                lines.append("    경고: {}".format(warning))
        else:
            status = "PASS" if passed else "FAIL"
            lines.append("  [{}] {}: {}".format(status, stage, detail))
            for warning in warnings:
                lines.append("    warning: {}".format(warning))

    all_passed = all(r.get("passed", False) for r in results)
    if korean:
        lines.append("")
        lines.append("전체 결과: {}".format("통과" if all_passed else "실패"))
    else:
        lines.append("")
        lines.append("Overall: {}".format("PASS" if all_passed else "FAIL"))
    return "\n".join(lines)
