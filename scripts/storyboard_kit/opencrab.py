"""OpenCrab workflow configuration and the opt-in submission path.

``references/opencrab.json`` is the single source of truth for project, workflow,
and package identifiers; ``SKILL.md`` and ``references/opencrab-workflow.md``
restate them for humans and a test guards against drift.

Submission is deliberately opt-in and uses only ``urllib.request`` from the
standard library. No test ever touches the network: ``--dry-run`` prints the
payload and stops.

A local LLM backend is available when ``OPENCRAB_LLM_CMD`` is set.  See
``llm_backend.py`` for details.
"""

from __future__ import annotations

import json
import logging
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, Optional

from .errors import ContractError, UsageError
from .llm_backend import ENV_LLM_CMD, submit_local  # noqa: F401

logger = logging.getLogger(__name__)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_CONFIG_PATH = REPO_ROOT / "references" / "opencrab.json"

ENV_ENDPOINT = "OPENCRAB_API_URL"
ENV_TOKEN = "OPENCRAB_API_TOKEN"

_CACHE: Dict[str, Dict[str, Any]] = {}


def load_config(path: Optional[Path] = None) -> Dict[str, Any]:
    """Load and cache the OpenCrab identifier configuration."""
    config_path = Path(path) if path else DEFAULT_CONFIG_PATH
    key = str(config_path)
    if key not in _CACHE:
        try:
            data = json.loads(config_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ContractError("Cannot read OpenCrab config {}: {}".format(config_path, exc)) from exc
        if not isinstance(data, dict):
            raise ContractError("OpenCrab config must be a JSON object")
        for required in ("project_id", "workflow_id", "package_nodes"):
            if required not in data:
                raise ContractError("OpenCrab config is missing {!r}".format(required))
        _CACHE[key] = data
    return _CACHE[key]


def build_payload(brief: Dict[str, Any], task_text: str, path: Optional[Path] = None) -> Dict[str, Any]:
    """Build the JSON body for one OpenCrab workflow run."""
    config = load_config(path)
    return {
        "project_id": config["project_id"],
        "workflow_id": config["workflow_id"],
        "task": task_text,
        "inputs": brief,
        "response_format": "json",
    }


def resolve_credentials(
    endpoint: Optional[str] = None,
    token: Optional[str] = None,
) -> tuple:
    """Resolve endpoint and token from arguments or the environment."""
    resolved_endpoint = endpoint or os.environ.get(ENV_ENDPOINT) or ""
    resolved_token = token or os.environ.get(ENV_TOKEN) or ""
    if not resolved_endpoint:
        raise UsageError(
            "No OpenCrab endpoint. Pass --endpoint or set {}. "
            "Use --dry-run to inspect the payload offline.".format(ENV_ENDPOINT)
        )
    if not resolved_token:
        raise UsageError(
            "No OpenCrab token. Set {}. Use --dry-run to inspect the payload offline.".format(ENV_TOKEN)
        )
    return resolved_endpoint, resolved_token


def submit(
    payload: Dict[str, Any],
    endpoint: Optional[str] = None,
    token: Optional[str] = None,
    timeout: int = 60,
) -> Dict[str, Any]:
    """POST a payload to the OpenCrab endpoint and return the decoded response.

    Assumes a bearer-token JSON POST; no official API contract is published yet.
    """
    resolved_endpoint, resolved_token = resolve_credentials(endpoint, token)
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        resolved_endpoint,
        data=body,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer {}".format(resolved_token),
        },
    )
    logger.info("submitting %d bytes to %s", len(body), resolved_endpoint)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        raise ContractError("OpenCrab returned HTTP {}: {}".format(exc.code, exc.reason)) from exc
    except urllib.error.URLError as exc:
        raise ContractError("Cannot reach OpenCrab at {}: {}".format(resolved_endpoint, exc.reason)) from exc
    except OSError as exc:
        raise ContractError("OpenCrab request to {} failed: {}".format(resolved_endpoint, exc)) from exc

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ContractError("OpenCrab response was not JSON: {}".format(exc)) from exc
    if not isinstance(data, dict):
        raise ContractError("OpenCrab response must be a JSON object")
    return data


def resolve_backend() -> str:
    """Determine which submission backend is available.

    Returns ``'local'`` when ``OPENCRAB_LLM_CMD`` is set, ``'remote'`` when
    ``OPENCRAB_API_URL`` is set, or raises ``UsageError`` when neither is
    configured.
    """
    if os.environ.get(ENV_LLM_CMD):
        return "local"
    if os.environ.get(ENV_ENDPOINT):
        return "remote"
    raise UsageError(
        "No submission backend configured. Set {} for a local LLM or {} for the "
        "remote API.".format(ENV_LLM_CMD, ENV_ENDPOINT)
    )
