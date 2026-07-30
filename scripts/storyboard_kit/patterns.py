"""Access to the machine-readable creative pattern registry.

``references/patterns.json`` is the single source of truth for pattern ids,
platform/runtime fit, and guardrails. Lookups never raise on an unknown pattern:
a poor fit produces warnings so ideation is not blocked.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from .errors import ContractError

logger = logging.getLogger(__name__)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_REGISTRY_PATH = REPO_ROOT / "references" / "patterns.json"

JOY_MECHANISMS = (
    "surprise",
    "humor",
    "relief",
    "participation",
    "identity",
    "wonder",
    "mastery",
)

CLAIM_RISK_LEVELS = ("low", "medium", "high")
RISK_ORDER = {"low": 0, "medium": 1, "high": 2}

_CACHE: Dict[str, Dict[str, Any]] = {}


def load_registry(path: Optional[Path] = None) -> Dict[str, Any]:
    """Load and cache the pattern registry."""
    registry_path = Path(path) if path else DEFAULT_REGISTRY_PATH
    key = str(registry_path)
    if key not in _CACHE:
        try:
            data = json.loads(registry_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ContractError("Cannot read pattern registry {}: {}".format(registry_path, exc)) from exc
        if not isinstance(data, dict) or not isinstance(data.get("patterns"), list):
            raise ContractError("Pattern registry must be an object with a 'patterns' list")
        _CACHE[key] = data
    return _CACHE[key]


def all_patterns(path: Optional[Path] = None) -> List[Dict[str, Any]]:
    """Return every registry entry."""
    return list(load_registry(path)["patterns"])


def get_pattern(pattern_id: object, path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    """Return one registry entry by id, or None when it is not registered."""
    if not isinstance(pattern_id, str) or not pattern_id.strip():
        return None
    wanted = pattern_id.strip()
    for pattern in load_registry(path)["patterns"]:
        if pattern.get("id") == wanted:
            return pattern
    return None


def check_pattern_fit(
    pattern_id: object,
    *,
    platform: Optional[str] = None,
    runtime_sec: Optional[int] = None,
    claim_risk: Optional[str] = None,
    path: Optional[Path] = None,
) -> List[str]:
    """Return advisory warnings about a pattern choice. Never raises for fit."""
    warnings: List[str] = []

    if pattern_id in (None, ""):
        return warnings

    pattern = get_pattern(pattern_id, path)
    if pattern is None:
        warnings.append(
            "selected_pattern.primary {!r} is not in references/patterns.json; "
            "no guardrails could be attached".format(pattern_id)
        )
        return warnings

    if platform and platform not in pattern.get("platform_fit", []):
        warnings.append(
            "pattern {} is not listed for platform {}; confirm the format still reads natively".format(
                pattern["id"], platform
            )
        )

    if runtime_sec is not None and runtime_sec not in pattern.get("runtime_fit", []):
        warnings.append(
            "pattern {} is tuned for runtimes {}; {}s will need a re-timed beat plan".format(
                pattern["id"], pattern.get("runtime_fit", []), runtime_sec
            )
        )

    if claim_risk in RISK_ORDER:
        allowed = pattern.get("claim_risk_allowed", "low")
        if RISK_ORDER.get(claim_risk, 0) > RISK_ORDER.get(allowed, 0):
            warnings.append(
                "pattern {} allows {} claim risk but the brief is {}; keep claims in required_inputs".format(
                    pattern["id"], allowed, claim_risk
                )
            )

    return warnings
