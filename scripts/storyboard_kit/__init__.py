"""Shared implementation for the ad-storyboard-planner skill scripts.

The two documented entry points (``scripts/normalize_storyboard_contract.py`` and
``scripts/storyboard_json_wrapper.py``) are thin CLI shims over this package.
"""

from __future__ import annotations

from .contract import BEATS, NEGATIVE, normalize_contract, normalize_prompt_blocks
from .errors import ContractError, UsageError
from .i18n import brief_is_korean, looks_korean
from .llm_backend import submit_local

__version__ = "0.2.0"

__all__ = [
    "BEATS",
    "NEGATIVE",
    "ContractError",
    "UsageError",
    "__version__",
    "brief_is_korean",
    "looks_korean",
    "normalize_contract",
    "normalize_prompt_blocks",
    "submit_local",
]
