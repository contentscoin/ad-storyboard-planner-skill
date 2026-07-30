"""Production pipeline stage tracking and validation.

Provides a structured production plan from a validated storyboard contract,
covering all stages from briefing through final export. Each stage maps to
concrete CLI commands and references the relevant contract fields.
"""

from __future__ import annotations

import copy
from typing import Any, Dict, List, Tuple

from .contract import normalize_contract
from .i18n import looks_korean as _looks_korean

PRODUCTION_STAGES: Tuple[str, ...] = (
    "briefing",
    "storyboard_generation",
    "contract_validation",
    "image_generation",
    "video_generation",
    "compositing",
    "quality_review",
    "final_export",
)

_IMAGE_KEYS = ("subject", "context", "composition", "lighting", "mood", "negative")
_VIDEO_KEYS = ("subject_motion", "camera_motion", "continuity", "duration_sec")
_EDIT_KEYS = ("cut_in", "cut_out", "rhythm", "why_this_shot_next")


def _contract_is_korean(contract: Dict[str, Any]) -> bool:
    """Detect Korean content in intake values."""
    intake = contract.get("intake")
    if not isinstance(intake, dict):
        return False
    for value in intake.values():
        if _looks_korean(value):
            return True
    return False


def _stage_label(stage: str, korean: bool) -> str:
    """Return a human-readable label for the stage, Korean if appropriate."""
    labels_ko: Dict[str, str] = {
        "briefing": "기획/브리핑",
        "storyboard_generation": "스토리보드 생성",
        "contract_validation": "계약서 검증",
        "image_generation": "이미지 생성",
        "video_generation": "영상 생성",
        "compositing": "편집/합성",
        "quality_review": "품질 검토",
        "final_export": "최종 내보내기",
    }
    labels_en: Dict[str, str] = {
        "briefing": "Planning / Briefing",
        "storyboard_generation": "Storyboard Generation",
        "contract_validation": "Contract Validation",
        "image_generation": "Image Generation",
        "video_generation": "Video Generation",
        "compositing": "Edit / Compositing",
        "quality_review": "Quality Review",
        "final_export": "Final Export",
    }
    if korean:
        return labels_ko.get(stage, stage)
    return labels_en.get(stage, stage)


def _beat_image_breakdown(beat: Dict[str, Any]) -> Dict[str, Any]:
    """Extract image generation details for one beat."""
    block = beat.get("image_prompt_block", {})
    return {
        "beat": beat.get("beat", ""),
        "timecode": beat.get("timecode", ""),
        "prompt_block": {key: block.get(key, "") for key in _IMAGE_KEYS},
    }


def _beat_video_breakdown(beat: Dict[str, Any]) -> Dict[str, Any]:
    """Extract video generation details for one beat."""
    block = beat.get("video_prompt_block", {})
    return {
        "beat": beat.get("beat", ""),
        "timecode": beat.get("timecode", ""),
        "prompt_block": {key: block.get(key, "") for key in _VIDEO_KEYS},
    }


def _beat_edit_breakdown(beat: Dict[str, Any]) -> Dict[str, Any]:
    """Extract edit decision details for one beat."""
    block = beat.get("edit_decision", {})
    return {
        "beat": beat.get("beat", ""),
        "timecode": beat.get("timecode", ""),
        "edit_decision": {key: block.get(key, "") for key in _EDIT_KEYS},
    }


def production_plan_from_contract(contract: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Generate a structured production plan from a normalized contract.

    The contract must already be normalized (via ``normalize_contract``).
    Returns a list of stage dicts, one per production stage.
    """
    storyboard = contract.get("storyboard", [])
    korean = _contract_is_korean(contract)
    runtime_plan = contract.get("runtime_plan", {})
    platform_profile = contract.get("platform_profile", {})

    stages: List[Dict[str, Any]] = []

    for stage_name in PRODUCTION_STAGES:
        stage: Dict[str, Any] = {
            "name": stage_name,
            "label": _stage_label(stage_name, korean),
            "status": "pending",
            "inputs": [],
            "outputs": [],
            "commands": [],
        }

        if stage_name == "briefing":
            stage["inputs"] = ["brief.json (ad brief with intake, pattern, storyboard skeleton)"]
            stage["outputs"] = ["brief.json (validated brief ready for generation)"]
            stage["commands"] = [
                "python3 scripts/storyboard_json_wrapper.py route-agent brief.json",
            ]

        elif stage_name == "storyboard_generation":
            stage["inputs"] = ["brief.json"]
            stage["outputs"] = ["response.md or response.json (raw model output)"]
            stage["commands"] = [
                "python3 scripts/storyboard_json_wrapper.py build-task brief.json",
                "python3 scripts/storyboard_json_wrapper.py submit-local brief.json",
            ]

        elif stage_name == "contract_validation":
            stage["inputs"] = ["response.md or response.json"]
            stage["outputs"] = ["contract.json (normalized 6-beat contract)"]
            stage["commands"] = [
                "python3 scripts/storyboard_json_wrapper.py normalize-response response.md",
                "python3 scripts/storyboard_json_wrapper.py validate contract.json",
            ]

        elif stage_name == "image_generation":
            stage["inputs"] = ["contract.json (image_prompt_block per beat)"]
            stage["outputs"] = ["beat_01.png ... beat_06.png"]
            stage["commands"] = [
                "# Use image_prompt_block fields for each beat",
            ]
            stage["beats"] = [_beat_image_breakdown(beat) for beat in storyboard]

        elif stage_name == "video_generation":
            stage["inputs"] = ["contract.json (video_prompt_block per beat)", "beat images"]
            stage["outputs"] = ["beat_01.mp4 ... beat_06.mp4"]
            stage["commands"] = [
                "# Use video_prompt_block fields for each beat",
            ]
            stage["beats"] = [_beat_video_breakdown(beat) for beat in storyboard]

        elif stage_name == "compositing":
            stage["inputs"] = ["beat videos", "contract.json (edit_decision per beat)"]
            stage["outputs"] = ["assembled_timeline.mp4"]
            stage["commands"] = [
                "# Assemble timeline using edit_decision cut_in/cut_out/rhythm",
            ]
            stage["beats"] = [_beat_edit_breakdown(beat) for beat in storyboard]

        elif stage_name == "quality_review":
            stage["inputs"] = ["assembled_timeline.mp4", "contract.json (quality_gates)"]
            stage["outputs"] = ["quality_report.json"]
            stage["commands"] = [
                "python3 scripts/storyboard_json_wrapper.py validate contract.json",
            ]
            stage["quality_gates"] = contract.get("quality_gates", {})

        elif stage_name == "final_export":
            stage["inputs"] = ["assembled_timeline.mp4", "quality_report.json"]
            stage["outputs"] = ["final_ad.mp4 (platform-optimized)"]
            stage["commands"] = [
                "# Export with platform settings: {}".format(
                    platform_profile.get("platform_id", "generic")
                ),
            ]
            stage["platform_profile"] = platform_profile
            stage["runtime_plan"] = runtime_plan

        stages.append(stage)

    return stages


def validate_production_readiness(contract: Dict[str, Any]) -> Dict[str, Any]:
    """Check whether a contract has all required fields for production.

    Returns a readiness report with per-stage status and overall readiness.
    Includes a duration budget check: the sum of video_prompt_block.duration_sec
    across all beats must equal runtime_plan.total_duration_sec.
    """
    storyboard = contract.get("storyboard", [])
    issues: List[str] = []
    beat_reports: List[Dict[str, Any]] = []

    if not isinstance(storyboard, list) or len(storyboard) != 6:
        issues.append("storyboard must contain exactly 6 beats, found {}".format(
            len(storyboard) if isinstance(storyboard, list) else 0
        ))
        return {
            "ready": False,
            "issues": issues,
            "beats": [],
        }

    duration_sum = 0
    has_all_durations = True

    for index, beat in enumerate(storyboard):
        beat_issues: List[str] = []

        # Check image_prompt_block
        image_block = beat.get("image_prompt_block")
        if not isinstance(image_block, dict):
            beat_issues.append("image_prompt_block missing or not an object")
        else:
            for key in _IMAGE_KEYS:
                if key == "negative":
                    continue  # negative has a default
                if not image_block.get(key):
                    beat_issues.append("image_prompt_block.{} is empty".format(key))

        # Check video_prompt_block
        video_block = beat.get("video_prompt_block")
        if not isinstance(video_block, dict):
            beat_issues.append("video_prompt_block missing or not an object")
            has_all_durations = False
        else:
            for key in ("subject_motion", "camera_motion", "continuity"):
                if not video_block.get(key):
                    beat_issues.append("video_prompt_block.{} is empty".format(key))
            dur = video_block.get("duration_sec")
            if not isinstance(dur, int):
                beat_issues.append("video_prompt_block.duration_sec is not an integer")
                has_all_durations = False
            else:
                duration_sum += dur

        # Check edit_decision
        edit_block = beat.get("edit_decision")
        if not isinstance(edit_block, dict):
            beat_issues.append("edit_decision missing or not an object")
        else:
            for key in _EDIT_KEYS:
                if not edit_block.get(key):
                    beat_issues.append("edit_decision.{} is empty".format(key))

        beat_reports.append({
            "beat": beat.get("beat", "beat_{}".format(index + 1)),
            "ready": len(beat_issues) == 0,
            "issues": beat_issues,
        })
        issues.extend(
            "beat[{}] ({}): {}".format(index, beat.get("beat", ""), issue)
            for issue in beat_issues
        )

    # Duration budget validation
    runtime_plan = contract.get("runtime_plan")
    if has_all_durations and isinstance(runtime_plan, dict):
        total_duration = runtime_plan.get("total_duration_sec")
        if isinstance(total_duration, int) and duration_sum != total_duration:
            issues.append(
                "duration budget mismatch: beat durations sum to {}s "
                "but runtime_plan.total_duration_sec is {}s".format(
                    duration_sum, total_duration
                )
            )

    return {
        "ready": len(issues) == 0,
        "issues": issues,
        "beats": beat_reports,
    }
