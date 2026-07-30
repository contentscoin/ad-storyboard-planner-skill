"""Shared implementation for the ad-storyboard-planner skill scripts.

The two documented entry points (``scripts/normalize_storyboard_contract.py`` and
``scripts/storyboard_json_wrapper.py``) are thin CLI shims over this package.
"""

from __future__ import annotations

from .agent_router import requirements_from_brief, route
from .contract import BEATS, NEGATIVE, normalize_contract, normalize_prompt_blocks
from .errors import ContractError, UsageError
from .harness import harness_summary, run_harness
from .i18n import brief_is_korean, looks_korean
from .llm_backend import build_llm_prompt, submit_local
from .production import production_plan_from_contract, validate_production_readiness
from .series import episode_briefs
from .tasks import build_task, extract_json

__version__ = "0.2.0"

__all__ = [
    "BEATS",
    "NEGATIVE",
    "ContractError",
    "UsageError",
    "__version__",
    "brief_is_korean",
    "build_llm_prompt",
    "build_task",
    "episode_briefs",
    "extract_json",
    "harness_summary",
    "looks_korean",
    "normalize_contract",
    "normalize_prompt_blocks",
    "production_plan_from_contract",
    "requirements_from_brief",
    "route",
    "run_harness",
    "submit_local",
    "validate_production_readiness",
]
