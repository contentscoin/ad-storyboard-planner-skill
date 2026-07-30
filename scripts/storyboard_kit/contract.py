"""Storyboard contract validation and normalization.

The six-beat count is a hard invariant: every runtime, platform, and series
episode contains exactly the six canonical beats, in order. Runtime variants
change timecodes and durations only.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Tuple

from .coerce import as_dict, ensure_int, ensure_str
from .errors import ContractError

logger = logging.getLogger(__name__)

BEATS: List[Tuple[str, str, int]] = [
    ("hook", "0-3s", 3),
    ("tension", "3-7s", 4),
    ("product_reveal", "7-12s", 5),
    ("demo_proof", "12-20s", 8),
    ("joy_payoff", "20-26s", 6),
    ("cta_memory_frame", "26-30s", 4),
]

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


def normalize_contract(contract: Dict[str, Any]) -> Dict[str, Any]:
    """Validate and fill defaults for a storyboard contract, in place."""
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

    for index, beat in enumerate(storyboard):
        if not isinstance(beat, dict):
            raise ContractError("storyboard[{}] must be an object".format(index))
        default_beat, default_timecode, default_duration = BEATS[index]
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

    return contract
