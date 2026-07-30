"""Runtime presets for the six-beat storyboard.

Every runtime keeps EXACTLY the six canonical beats in order. A runtime variant
changes timecodes and ``duration_sec`` only; it never changes the beat count.

Unsupported runtimes are proportionally scaled from the 30s preset with a
warning, never a hard failure: missing or unusual information blocks claims, not
ideation.
"""

from __future__ import annotations

import logging
from typing import Dict, List, Tuple

logger = logging.getLogger(__name__)

BEAT_NAMES: Tuple[str, ...] = (
    "hook",
    "tension",
    "product_reveal",
    "demo_proof",
    "joy_payoff",
    "cta_memory_frame",
)

BeatPlan = List[Tuple[str, str, int]]

RUNTIME_PRESETS: Dict[int, BeatPlan] = {
    15: [
        ("hook", "0-2s", 2),
        ("tension", "2-4s", 2),
        ("product_reveal", "4-7s", 3),
        ("demo_proof", "7-10s", 3),
        ("joy_payoff", "10-13s", 3),
        ("cta_memory_frame", "13-15s", 2),
    ],
    30: [
        ("hook", "0-3s", 3),
        ("tension", "3-7s", 4),
        ("product_reveal", "7-12s", 5),
        ("demo_proof", "12-20s", 8),
        ("joy_payoff", "20-26s", 6),
        ("cta_memory_frame", "26-30s", 4),
    ],
    60: [
        ("hook", "0-5s", 5),
        ("tension", "5-13s", 8),
        ("product_reveal", "13-23s", 10),
        ("demo_proof", "23-40s", 17),
        ("joy_payoff", "40-52s", 12),
        ("cta_memory_frame", "52-60s", 8),
    ],
}

DEFAULT_RUNTIME_SEC = 30

#: Backward-compatible alias. ``contract.BEATS`` re-exports this.
BEATS: BeatPlan = RUNTIME_PRESETS[DEFAULT_RUNTIME_SEC]

PRESET_LABELS: Dict[int, str] = {15: "15s", 30: "30s", 60: "60s"}


def _weights() -> List[int]:
    return [duration for _, _, duration in RUNTIME_PRESETS[DEFAULT_RUNTIME_SEC]]


def _timecodes(durations: List[int]) -> BeatPlan:
    plan: BeatPlan = []
    start = 0
    for name, duration in zip(BEAT_NAMES, durations):
        end = start + duration
        plan.append((name, "{}-{}s".format(start, end), duration))
        start = end
    return plan


def scale_plan(runtime_sec: int) -> BeatPlan:
    """Scale the 30s weights to ``runtime_sec`` using largest-remainder rounding.

    Durations are integers that sum exactly to ``runtime_sec`` and are each at
    least 1 second.
    """
    beat_count = len(BEAT_NAMES)
    if runtime_sec < beat_count:
        runtime_sec = beat_count
    weights = _weights()
    total_weight = sum(weights)

    exact = [weight * runtime_sec / total_weight for weight in weights]
    floors = [max(1, int(value)) for value in exact]

    # Largest-remainder distribution of whatever is left after flooring.
    remainder = runtime_sec - sum(floors)
    if remainder > 0:
        order = sorted(range(beat_count), key=lambda i: (-(exact[i] - int(exact[i])), i))
        for step in range(remainder):
            floors[order[step % beat_count]] += 1
    elif remainder < 0:
        # Flooring to a minimum of 1 overshot; trim the largest beats first.
        order = sorted(range(beat_count), key=lambda i: (-floors[i], i))
        index = 0
        while remainder < 0:
            candidate = order[index % beat_count]
            if floors[candidate] > 1:
                floors[candidate] -= 1
                remainder += 1
            index += 1

    return _timecodes(floors)


def resolve_beat_plan(runtime_sec: object) -> Tuple[BeatPlan, int, List[str]]:
    """Resolve a requested runtime into a beat plan.

    Returns ``(plan, runtime_sec, warnings)``. Exact presets are returned as-is;
    anything else is scaled. Missing, unparseable, or non-positive input falls
    back to the 30s preset with a warning.
    """
    warnings: List[str] = []

    if runtime_sec in (None, ""):
        warnings.append("runtime_sec missing; defaulting to the {}s preset".format(DEFAULT_RUNTIME_SEC))
        return RUNTIME_PRESETS[DEFAULT_RUNTIME_SEC], DEFAULT_RUNTIME_SEC, warnings

    try:
        requested = int(float(runtime_sec))  # type: ignore[arg-type]
    except (TypeError, ValueError):
        warnings.append(
            "runtime_sec {!r} is not a number; defaulting to the {}s preset".format(runtime_sec, DEFAULT_RUNTIME_SEC)
        )
        return RUNTIME_PRESETS[DEFAULT_RUNTIME_SEC], DEFAULT_RUNTIME_SEC, warnings

    if requested <= 0:
        warnings.append(
            "runtime_sec {} must be positive; defaulting to the {}s preset".format(requested, DEFAULT_RUNTIME_SEC)
        )
        return RUNTIME_PRESETS[DEFAULT_RUNTIME_SEC], DEFAULT_RUNTIME_SEC, warnings

    if requested in RUNTIME_PRESETS:
        return RUNTIME_PRESETS[requested], requested, warnings

    beat_count = len(BEAT_NAMES)
    if requested < beat_count:
        warnings.append(
            "runtime_sec {}s is shorter than the six-beat minimum; raised to {}s".format(requested, beat_count)
        )
        requested = beat_count

    warnings.append(
        "runtime_sec {}s has no preset; scaled the 30s proportions to {}s".format(requested, requested)
    )
    return scale_plan(requested), requested, warnings


def preset_label(runtime_sec: int) -> str:
    """Return ``"15s"``/``"30s"``/``"60s"`` for presets, ``"scaled"`` otherwise."""
    return PRESET_LABELS.get(runtime_sec, "scaled")
