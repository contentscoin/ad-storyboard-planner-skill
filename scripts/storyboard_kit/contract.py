"""Storyboard contract validation and normalization.

The six-beat count is a hard invariant: every runtime, platform, and series
episode contains exactly the six canonical beats, in order. Runtime variants
change timecodes and durations only.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Tuple

from .coerce import as_dict, ensure_int, ensure_str
from .errors import ContractError
from .patterns import check_pattern_fit, get_pattern
from .platforms import resolve_platform
from .runtime import RUNTIME_PRESETS, preset_label, resolve_beat_plan
from .series import normalize_series

logger = logging.getLogger(__name__)

#: Backward-compatible alias of the 30s preset.
BEATS: List[Tuple[str, str, int]] = RUNTIME_PRESETS[30]

NEGATIVE = (
    "no source asset, actor, line, frame, logo, costume, layout, art-direction, "
    "celebrity, thumbnail, Korean reference scene, or frame clone copying"
)


def normalize_prompt_blocks(beat: Dict[str, Any], default_duration: int) -> None:
    """Force the three prompt blocks of one beat into their object shapes."""
    image = as_dict(beat.get("image_prompt_block"), "image_prompt_block")
    for key in ["subject", "context", "composition", "lighting", "mood"]:
        ensure_str(image, key)
    image["negative"] = image.get("negative") or NEGATIVE
    beat["image_prompt_block"] = image

    video = as_dict(beat.get("video_prompt_block"), "video_prompt_block")
    for key in ["subject_motion", "camera_motion", "continuity"]:
        ensure_str(video, key)
    ensure_int(video, "duration_sec", default_duration)
    beat["video_prompt_block"] = video

    edit = as_dict(beat.get("edit_decision"), "edit_decision")
    for key in ["cut_in", "cut_out", "rhythm", "why_this_shot_next"]:
        ensure_str(edit, key)
    beat["edit_decision"] = edit


def _pattern_notes(
    selected: Dict[str, Any],
    platform_id: str,
    runtime_sec: int,
    claim_risk: Any,
) -> Tuple[List[str], List[str]]:
    """Return ``(fit_warnings, guardrails)`` for the selected pattern.

    Never raises: an unknown or ill-fitting pattern is recorded, not rejected.
    """
    primary = selected.get("primary")
    if primary in (None, ""):
        return [], []
    try:
        fit_notes = check_pattern_fit(
            primary,
            platform=platform_id,
            runtime_sec=runtime_sec,
            claim_risk=claim_risk if isinstance(claim_risk, str) else None,
        )
        pattern = get_pattern(primary)
    except ContractError as exc:
        logger.warning("pattern registry unavailable: %s", exc)
        return [], []
    guardrails = list(pattern.get("guardrails", [])) if pattern is not None else []
    return fit_notes, guardrails


def normalize_contract(
    contract: Dict[str, Any],
    agent_routing: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Validate and fill defaults for a storyboard contract, in place.

    ``agent_routing`` is recorded verbatim when supplied. Routing is never
    performed here, so normalization stays independent of the environment.
    """
    if not isinstance(contract, dict):
        raise ContractError("Contract root must be a JSON object")

    contract.setdefault("intake", {})
    contract.setdefault("selected_pattern", {})
    contract.setdefault("reference_evidence_summary", {})
    contract.setdefault("cta", {"wording": "", "visual_treatment": "", "single_action": True})
    contract.setdefault("assumptions", [])
    contract.setdefault("required_inputs", [])
    contract.setdefault("quality_gates", {})
    contract.setdefault("reference_distance_summary", "")

    storyboard = contract.get("storyboard")
    if not isinstance(storyboard, list):
        raise ContractError("storyboard must be a list")
    if len(storyboard) != 6:
        raise ContractError("storyboard must contain exactly 6 beats, found {}".format(len(storyboard)))

    warnings: List[str] = []
    intake = contract["intake"] if isinstance(contract.get("intake"), dict) else {}
    contract["intake"] = intake
    beat_plan, runtime_sec, runtime_warnings = resolve_beat_plan(intake.get("runtime_sec"))
    warnings.extend(runtime_warnings)

    platform_id, platform_profile, platform_warnings = resolve_platform(intake.get("platform"))
    warnings.extend(platform_warnings)
    if not intake.get("aspect_ratio"):
        intake["aspect_ratio"] = platform_profile["aspect_ratio"]
    max_runtime = platform_profile["max_runtime_sec"]
    if runtime_sec > max_runtime:
        platform_warnings.append(
            "runtime {}s exceeds the {}s maximum for {}; plan a cutdown or change placement".format(
                runtime_sec, max_runtime, platform_id
            )
        )
        warnings.append(platform_warnings[-1])

    for index, beat in enumerate(storyboard):
        if not isinstance(beat, dict):
            raise ContractError("storyboard[{}] must be an object".format(index))
        default_beat, default_timecode, default_duration = beat_plan[index]
        beat.setdefault("beat", default_beat)
        beat.setdefault("timecode", default_timecode)
        for key in [
            "frame_anchor",
            "story_function",
            "visual_composition",
            "character_direction",
            "risk_note",
        ]:
            ensure_str(beat, key)
        beat.setdefault("product_cue", {"visible": False, "cue_type": "", "role": "", "prominence": ""})
        beat.setdefault("delight_cue", {"mechanism": "", "linked_to_product": True, "why_product_matters": ""})
        normalize_prompt_blocks(beat, default_duration)

    if not isinstance(contract["required_inputs"], list):
        raise ContractError("required_inputs must be a list")
    if not isinstance(contract["assumptions"], list):
        contract["assumptions"] = [str(contract["assumptions"])]

    contract["runtime_plan"] = {
        "runtime_sec": runtime_sec,
        "preset": preset_label(runtime_sec),
        "total_duration_sec": sum(duration for _, _, duration in beat_plan),
        "notes": list(runtime_warnings),
    }

    platform_block: Dict[str, Any] = {"platform_id": platform_id}
    platform_block.update(platform_profile)
    platform_block["notes"] = list(platform_warnings)
    contract["platform_profile"] = platform_block

    selected = contract["selected_pattern"] if isinstance(contract.get("selected_pattern"), dict) else {}
    contract["selected_pattern"] = selected
    fit_notes, guardrails = _pattern_notes(selected, platform_id, runtime_sec, intake.get("risk_boundary_level"))
    selected["registry_notes"] = fit_notes + guardrails
    warnings.extend(fit_notes)

    # Only touch the series block when the caller supplied one, so single-spot
    # contracts stay byte-identical.
    if "series" in contract:
        contract["series"] = normalize_series(contract["series"], warnings)

    if agent_routing is not None:
        contract["agent_routing"] = agent_routing

    for message in warnings:
        logger.warning("%s", message)

    return contract
