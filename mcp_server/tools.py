"""Tool definitions and handlers for the MCP server.

Each tool maps to a storyboard_kit function. Tools are described using
JSON Schema for their input parameters.
"""

from __future__ import annotations

import sys
from typing import Any, Callable, Dict, List

# Ensure the scripts directory is importable so storyboard_kit can be found.
import os

_scripts_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts")
if _scripts_dir not in sys.path:
    sys.path.insert(0, _scripts_dir)

import storyboard_kit  # noqa: E402


# ---------------------------------------------------------------------------
# Tool definitions
# ---------------------------------------------------------------------------

TOOL_DEFINITIONS: List[Dict[str, Any]] = [
    {
        "name": "normalize_contract",
        "description": "Normalize a storyboard contract JSON, enforcing 6-beat structure and required fields.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "contract": {
                    "type": "object",
                    "description": "Raw storyboard contract to normalize",
                },
                "agent_routing": {
                    "type": "object",
                    "description": "Optional agent routing decision to attach",
                },
            },
            "required": ["contract"],
        },
    },
    {
        "name": "build_task",
        "description": "Render a task prompt from a brief JSON, suitable for LLM submission.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "brief": {
                    "type": "object",
                    "description": "Brief JSON to render as a task prompt",
                },
            },
            "required": ["brief"],
        },
    },
    {
        "name": "validate_contract",
        "description": "Validate a contract for production readiness. Returns ready status, issues, and per-beat info.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "contract": {
                    "type": "object",
                    "description": "Contract to validate for production readiness",
                },
            },
            "required": ["contract"],
        },
    },
    {
        "name": "run_harness",
        "description": "Run the full validation harness on a brief/contract, returning per-stage results.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "brief": {
                    "type": "object",
                    "description": "Brief or contract to run through the harness",
                },
                "options": {
                    "type": "object",
                    "description": "Optional harness configuration options",
                },
            },
            "required": ["brief"],
        },
    },
    {
        "name": "production_plan",
        "description": "Generate a production plan from a normalized storyboard contract.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "contract": {
                    "type": "object",
                    "description": "Normalized contract for production planning",
                },
            },
            "required": ["contract"],
        },
    },
    {
        "name": "route_agent",
        "description": "Derive routing requirements from a brief and select the best agent.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "brief": {
                    "type": "object",
                    "description": "Brief to derive routing requirements from",
                },
            },
            "required": ["brief"],
        },
    },
    {
        "name": "plan_series",
        "description": "Plan a multi-episode series from a base brief, generating per-episode variants.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "brief": {
                    "type": "object",
                    "description": "Base brief for the series",
                },
                "episode_count": {
                    "type": "integer",
                    "description": "Number of episodes to plan",
                    "minimum": 1,
                },
            },
            "required": ["brief", "episode_count"],
        },
    },
]

# ---------------------------------------------------------------------------
# Tool handlers
# ---------------------------------------------------------------------------


def _handle_normalize_contract(arguments: Dict[str, Any]) -> Any:
    """Normalize a storyboard contract."""
    contract = arguments["contract"]
    agent_routing = arguments.get("agent_routing")
    return storyboard_kit.normalize_contract(contract, agent_routing=agent_routing)


def _handle_build_task(arguments: Dict[str, Any]) -> Any:
    """Build a task prompt from a brief."""
    return storyboard_kit.build_task(arguments["brief"])


def _handle_validate_contract(arguments: Dict[str, Any]) -> Any:
    """Validate a contract for production readiness."""
    return storyboard_kit.validate_production_readiness(arguments["contract"])


def _handle_run_harness(arguments: Dict[str, Any]) -> Any:
    """Run the validation harness."""
    brief = arguments["brief"]
    options = arguments.get("options")
    stages = storyboard_kit.run_harness(brief, options=options)
    all_passed = all(s.get("passed", False) for s in stages)
    summary = storyboard_kit.harness_summary(stages)
    return {"stages": stages, "all_passed": all_passed, "summary": summary}


def _handle_production_plan(arguments: Dict[str, Any]) -> Any:
    """Generate a production plan."""
    return storyboard_kit.production_plan_from_contract(arguments["contract"])


def _handle_route_agent(arguments: Dict[str, Any]) -> Any:
    """Route to the best agent."""
    requirements = storyboard_kit.requirements_from_brief(arguments["brief"])
    decision = storyboard_kit.route(requirements)
    return {"requirements": requirements, "decision": decision}


def _handle_plan_series(arguments: Dict[str, Any]) -> Any:
    """Plan a multi-episode series."""
    brief = arguments["brief"]
    episode_count = arguments["episode_count"]
    return storyboard_kit.episode_briefs(brief, episode_count)


# Map tool names to their handler functions.
TOOL_HANDLERS: Dict[str, Callable[[Dict[str, Any]], Any]] = {
    "normalize_contract": _handle_normalize_contract,
    "build_task": _handle_build_task,
    "validate_contract": _handle_validate_contract,
    "run_harness": _handle_run_harness,
    "production_plan": _handle_production_plan,
    "route_agent": _handle_route_agent,
    "plan_series": _handle_plan_series,
}
