"""Build strict model tasks from briefs and recover JSON from model responses."""

from __future__ import annotations

import json
import logging
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from .errors import ContractError

logger = logging.getLogger(__name__)

SCHEMA_REQUIREMENTS = """Return JSON only. Do not include Markdown.
The root object must contain:
- intake
- selected_pattern
- reference_evidence_summary with global_award_logic and korean_style_logic
- storyboard: exactly 6 beat objects
- cta
- assumptions
- required_inputs
- quality_gates
- reference_distance_summary

Each storyboard beat must include:
- beat
- timecode
- frame_anchor
- story_function
- visual_composition
- character_direction
- product_cue object
- delight_cue object
- image_prompt_block object with subject, context, composition, lighting, mood, negative
- video_prompt_block object with subject_motion, camera_motion, continuity, duration_sec
- edit_decision object with cut_in, cut_out, rhythm, why_this_shot_next
- risk_note

Do not write image_prompt_block, video_prompt_block, or edit_decision as a string.
required_inputs must be [] unless there is a true blocker.
Do not choose proof_experiment without proof assets, comparison, metric, expert evidence, test, substantiated ingredient story, or claim-risk need.
Do not copy any source ad, actor, line, costume, thumbnail, layout, prop arrangement, logo, scene composition, art direction, or frame.
"""


def read_json(path: Path) -> Dict[str, Any]:
    """Read a JSON object from ``path``.

    ``OSError`` propagates so the CLI can report it as an I/O error (exit 3);
    invalid JSON becomes a ``ContractError`` (exit 1).
    """
    text = path.read_text(encoding="utf-8-sig")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ContractError("Cannot read JSON from {}: {}".format(path, exc)) from exc
    if not isinstance(data, dict):
        raise ContractError("Brief JSON must be an object")
    logger.debug("loaded JSON object from %s with %d top-level keys", path, len(data))
    return data


def write_text(path: Optional[Path], text: str) -> None:
    """Write ``text`` to ``path``, or to stdout when ``path`` is None."""
    if path:
        path.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)


def build_task(brief: Dict[str, Any]) -> str:
    """Render the strict storyboard task prompt for one brief."""
    brief_text = json.dumps(brief, ensure_ascii=False, indent=2)
    return (
        "Generate a complete original advertising storyboard contract from this brief.\n\n"
        "Brief JSON:\n{}\n\n{}".format(brief_text, SCHEMA_REQUIREMENTS)
    )


def extract_json(text: str) -> Dict[str, Any]:
    """Recover the first JSON object from a fenced or raw model response."""
    fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.DOTALL | re.IGNORECASE)
    candidates = []
    if fenced:
        candidates.append(fenced.group(1))
    candidates.append(text.strip())

    raw = text
    first = raw.find("{")
    last = raw.rfind("}")
    if first != -1 and last != -1 and last > first:
        candidates.append(raw[first : last + 1])

    errors: List[str] = []
    for candidate in candidates:
        try:
            data = json.loads(candidate)
        except json.JSONDecodeError as exc:
            errors.append(str(exc))
            continue
        if isinstance(data, dict):
            return data
        errors.append("decoded JSON was not an object")
    raise ContractError("No valid JSON object found in response: " + "; ".join(errors[-3:]))
