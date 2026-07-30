"""Series-campaign planning across linked episodes.

Every episode is still a complete six-beat spot with its own single-action CTA.
A series adds continuity, it never splits one storyboard across episodes.
"""

from __future__ import annotations

import copy
import logging
from typing import Any, Dict, List, Tuple

from .coerce import ensure_str
from .errors import ContractError

logger = logging.getLogger(__name__)

ARC_ROLES: Tuple[str, ...] = ("pilot", "escalation", "variation", "payoff", "finale")

CONTINUITY_INSTRUCTIONS = (
    "Series continuity rules for this episode:\n"
    "- Carry forward the continuity anchors listed in the series block.\n"
    "- Do not re-explain the product from scratch; assume the anchors are already familiar.\n"
    "- This episode must still contain exactly six beats.\n"
    "- This episode must still land its own single-action CTA.\n"
    "- This episode must still make the product cause the delight on its own.\n"
)


def default_arc_roles(episode_count: int) -> List[str]:
    """Assign arc roles across ``episode_count`` episodes.

    1 -> pilot; 2 -> pilot, payoff; 3 -> pilot, escalation, payoff;
    4+ -> pilot, escalation..., payoff, finale.
    """
    if episode_count < 1:
        raise ContractError("episode_count must be at least 1, got {}".format(episode_count))
    if episode_count == 1:
        return ["pilot"]
    if episode_count == 2:
        return ["pilot", "payoff"]
    if episode_count == 3:
        return ["pilot", "escalation", "payoff"]
    middle = ["escalation"] * (episode_count - 3)
    return ["pilot"] + middle + ["payoff", "finale"]


def normalize_series(block: object, warnings: List[str]) -> Dict[str, Any]:
    """Validate and fill defaults for a series block.

    Raises only on genuinely contradictory input: a non-positive episode count, or
    an episode index outside ``1..episode_count``. An unknown ``arc_role`` is
    coerced to the positional default with a warning.
    """
    if block in (None, ""):
        data: Dict[str, Any] = {}
    elif isinstance(block, dict):
        data = dict(block)
    else:
        raise ContractError("series must be an object, not {}".format(type(block).__name__))

    try:
        episode_count = int(data.get("episode_count", 1))
    except (TypeError, ValueError):
        raise ContractError("series.episode_count must be an integer") from None
    if episode_count < 1:
        raise ContractError("series.episode_count must be at least 1, got {}".format(episode_count))

    try:
        episode_index = int(data.get("episode_index", 1))
    except (TypeError, ValueError):
        raise ContractError("series.episode_index must be an integer") from None
    if episode_index < 1:
        raise ContractError("series.episode_index must be at least 1, got {}".format(episode_index))
    if episode_index > episode_count:
        raise ContractError(
            "series.episode_index {} exceeds episode_count {}".format(episode_index, episode_count)
        )

    roles = default_arc_roles(episode_count)
    positional_role = roles[episode_index - 1]
    arc_role = data.get("arc_role")
    if arc_role in (None, ""):
        arc_role = positional_role
    elif arc_role not in ARC_ROLES:
        warnings.append(
            "series.arc_role {!r} is not one of {}; using {!r}".format(arc_role, list(ARC_ROLES), positional_role)
        )
        arc_role = positional_role

    anchors = data.get("continuity_anchors") or []
    if not isinstance(anchors, list):
        anchors = [str(anchors)]

    normalized: Dict[str, Any] = {
        "campaign_id": data.get("campaign_id") or "",
        "episode_index": episode_index,
        "episode_count": episode_count,
        "arc_role": arc_role,
        "continuity_anchors": [str(anchor) for anchor in anchors],
        "carryover_from_previous": data.get("carryover_from_previous") or "",
        "setup_for_next": data.get("setup_for_next") or "",
    }
    ensure_str(normalized, "campaign_id")
    ensure_str(normalized, "carryover_from_previous")
    ensure_str(normalized, "setup_for_next")
    return normalized


def episode_briefs(brief: Dict[str, Any], episode_count: int) -> List[Dict[str, Any]]:
    """Clone a brief once per episode, injecting the per-episode series block."""
    roles = default_arc_roles(episode_count)
    base_series = brief.get("series") if isinstance(brief.get("series"), dict) else {}
    campaign_id = base_series.get("campaign_id") or ""
    anchors = base_series.get("continuity_anchors") or []
    if not isinstance(anchors, list):
        anchors = [str(anchors)]

    episodes: List[Dict[str, Any]] = []
    for index, role in enumerate(roles, start=1):
        episode = copy.deepcopy(brief)
        episode["series"] = {
            "campaign_id": campaign_id,
            "episode_index": index,
            "episode_count": episode_count,
            "arc_role": role,
            "continuity_anchors": [str(anchor) for anchor in anchors],
            "carryover_from_previous": "" if index == 1 else "continue from episode {}".format(index - 1),
            "setup_for_next": "" if index == episode_count else "set up episode {}".format(index + 1),
        }
        episodes.append(episode)
    return episodes
