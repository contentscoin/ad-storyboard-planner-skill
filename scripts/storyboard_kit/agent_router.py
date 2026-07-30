"""Deterministic agent routing.

``agents/routing.json`` is the machine-readable source of truth (pyyaml is not
available in the verification runtime). Scoring is fully deterministic and ties
break on the lower ``priority`` then the alphabetically first id, so the same
requirements always select the same agent.

Routing is never performed inside ``normalize_contract``; the caller passes a
decision in. That keeps normalization independent of the environment.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from .errors import ContractError
from .platforms import resolve_platform
from .runtime import resolve_beat_plan

logger = logging.getLogger(__name__)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_ROUTING_PATH = REPO_ROOT / "agents" / "routing.json"

SCORE_STRICT_JSON = 3
SCORE_SERIES = 2
SCORE_KOREAN = 2
SCORE_RUNTIME = 1
SCORE_IMAGE_RICHNESS = 1

_CACHE: Dict[str, Dict[str, Any]] = {}


def load_routing(path: Optional[Path] = None) -> Dict[str, Any]:
    """Load and cache the routing table."""
    routing_path = Path(path) if path else DEFAULT_ROUTING_PATH
    key = str(routing_path)
    if key not in _CACHE:
        try:
            data = json.loads(routing_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ContractError("Cannot read routing table {}: {}".format(routing_path, exc)) from exc
        if not isinstance(data, dict) or not isinstance(data.get("agents"), list) or not data["agents"]:
            raise ContractError("Routing table must be an object with a non-empty 'agents' list")
        if not data.get("default"):
            raise ContractError("Routing table must declare a 'default' agent id")
        _CACHE[key] = data
    return _CACHE[key]


def _looks_korean(value: object) -> bool:
    """True when a string contains any Hangul syllable or Jamo codepoint."""
    if not isinstance(value, str):
        return False
    for char in value:
        code = ord(char)
        if 0xAC00 <= code <= 0xD7A3 or 0x1100 <= code <= 0x11FF or 0x3130 <= code <= 0x318F:
            return True
    return False


def requirements_from_brief(brief: Dict[str, Any]) -> Dict[str, Any]:
    """Derive routing requirements from a brief or contract."""
    if not isinstance(brief, dict):
        raise ContractError("Brief must be an object")

    intake = brief.get("intake") if isinstance(brief.get("intake"), dict) else {}
    _, runtime_sec, _ = resolve_beat_plan(intake.get("runtime_sec"))
    platform_id, _, _ = resolve_platform(intake.get("platform"))

    language = brief.get("language") or intake.get("language")
    korean = language in ("ko", "kr", "korean") or any(
        _looks_korean(value) for value in intake.values() if isinstance(value, str)
    )

    return {
        "needs_strict_json": bool(brief.get("strict_contract_mode", True)),
        "runtime_sec": runtime_sec,
        "platform": platform_id,
        "needs_series": isinstance(brief.get("series"), dict),
        "korean": bool(korean),
    }


def score_agent(agent: Dict[str, Any], requirements: Dict[str, Any]) -> int:
    """Score one agent against the requirements. Deterministic, no randomness."""
    capabilities = agent.get("capabilities") or {}
    score = 0

    if requirements.get("needs_strict_json") and capabilities.get("strict_json"):
        score += SCORE_STRICT_JSON
    if requirements.get("needs_series") and capabilities.get("supports_series"):
        score += SCORE_SERIES
    if requirements.get("korean") and capabilities.get("korean_fluent"):
        score += SCORE_KOREAN

    runtime_sec = requirements.get("runtime_sec")
    if isinstance(runtime_sec, int) and runtime_sec <= int(capabilities.get("max_runtime_sec", 0)):
        score += SCORE_RUNTIME

    if capabilities.get("image_prompt_richness") == "high":
        score += SCORE_IMAGE_RICHNESS

    return score


def _reason(agent: Dict[str, Any], requirements: Dict[str, Any], score: int) -> str:
    capabilities = agent.get("capabilities") or {}
    reasons: List[str] = []
    if requirements.get("needs_strict_json") and capabilities.get("strict_json"):
        reasons.append("emits strict JSON")
    if requirements.get("needs_series") and capabilities.get("supports_series"):
        reasons.append("supports series campaigns")
    if requirements.get("korean") and capabilities.get("korean_fluent"):
        reasons.append("Korean fluent")
    runtime_sec = requirements.get("runtime_sec")
    if isinstance(runtime_sec, int) and runtime_sec <= int(capabilities.get("max_runtime_sec", 0)):
        reasons.append("tuned for {}s runtimes".format(runtime_sec))
    if capabilities.get("image_prompt_richness") == "high":
        reasons.append("rich image prompts")
    if not reasons:
        reasons.append("no differentiating capability matched")
    return "{} scored {}: {}".format(agent["id"], score, ", ".join(reasons))


def route(requirements: Dict[str, Any], path: Optional[Path] = None) -> Dict[str, Any]:
    """Select an agent for the given requirements.

    An empty requirements mapping returns the declared default without scoring.
    """
    table = load_routing(path)
    agents = table["agents"]

    if not requirements:
        default_id = table["default"]
        selected = next((agent for agent in agents if agent["id"] == default_id), agents[0])
        return {
            "selected_agent": selected["id"],
            "score": 0,
            "reason": "no requirements supplied; using the declared default {}".format(selected["id"]),
            "fallbacks": [item for item in selected.get("fallbacks", []) if item != selected["id"]],
            "considered": [agent["id"] for agent in agents],
        }

    scored = [(score_agent(agent, requirements), agent.get("priority", 99), agent["id"], agent) for agent in agents]
    scored.sort(key=lambda row: (-row[0], row[1], row[2]))
    best_score, _, _, best = scored[0]

    decision = {
        "selected_agent": best["id"],
        "score": best_score,
        "reason": _reason(best, requirements, best_score),
        "fallbacks": [item for item in best.get("fallbacks", []) if item != best["id"]],
        "considered": [
            {"agent": row[3]["id"], "score": row[0], "priority": row[1]}
            for row in scored
        ],
    }
    logger.info("routed to %s with score %d", decision["selected_agent"], best_score)
    return decision
