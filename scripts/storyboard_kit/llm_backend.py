"""Local LLM invocation backend for offline storyboard generation.

When ``OPENCRAB_LLM_CMD`` is set (e.g. ``ollama run mistral``), the skill can
generate storyboard contracts without touching the network.  The command
receives the formatted prompt on stdin and must write its response to stdout.

Trust boundary
--------------
``OPENCRAB_LLM_CMD`` (or ``--llm-cmd``) is treated as an operator-controlled
value.  It MUST NOT be populated from untrusted sources (web forms, webhook
payloads, network-fetched config files).  The value is split with
``shlex.split`` and executed without a shell, which blocks injection
metacharacters but does not substitute for input validation at the call site.
"""

from __future__ import annotations

import json
import logging
import os
import shlex
import subprocess
from typing import Any, Dict, Optional

from .errors import ContractError, UsageError
from .tasks import SCHEMA_REQUIREMENTS, extract_json

logger = logging.getLogger(__name__)

ENV_LLM_CMD = "OPENCRAB_LLM_CMD"


def build_llm_prompt(payload: Dict[str, Any]) -> str:
    """Format an OpenCrab payload into a prompt suitable for a local LLM.

    The prompt includes the brief JSON and schema requirements so the model
    knows what to produce.
    """
    brief = payload.get("inputs") or {}
    task_text = payload.get("task") or ""

    lines = [
        "You are an advertising storyboard generator.",
        "",
        "## Task",
        "",
        task_text,
        "",
        "## Brief",
        "",
        json.dumps(brief, ensure_ascii=False, indent=2),
        "",
        "## Output Requirements",
        "",
        SCHEMA_REQUIREMENTS.strip(),
        "",
    ]
    return "\n".join(lines)


def parse_llm_response(raw_output: str) -> Dict[str, Any]:
    """Extract a JSON storyboard contract from raw LLM output.

    Delegates to ``extract_json`` which handles fenced code blocks, raw JSON,
    and preamble text before/after the object.
    """
    return extract_json(raw_output)


def resolve_llm_cmd(llm_cmd: Optional[str] = None) -> str:
    """Resolve the LLM command from the argument or the environment.

    Returns the resolved command string or raises ``UsageError`` if neither is
    available.
    """
    resolved = llm_cmd or os.environ.get(ENV_LLM_CMD) or ""
    if not resolved:
        raise UsageError(
            "No local LLM command configured. Pass --llm-cmd or set {}. "
            "Use --dry-run to inspect the prompt offline.".format(ENV_LLM_CMD)
        )
    return resolved


def invoke_local_llm(
    prompt: str,
    llm_cmd: Optional[str] = None,
    timeout: int = 120,
) -> str:
    """Invoke a local LLM command, passing *prompt* on stdin.

    Returns the raw stdout text from the command.  Raises ``ContractError`` when
    the command exits with a non-zero code.

    The command string is split with :func:`shlex.split` and executed without a
    shell to prevent injection via metacharacters.
    """
    cmd = resolve_llm_cmd(llm_cmd)
    logger.info("invoking local LLM: %s", cmd)
    try:
        argv = shlex.split(cmd)
    except ValueError as exc:
        raise ContractError(
            "Cannot parse LLM command {!r}: {}".format(cmd, exc)
        ) from exc
    try:
        result = subprocess.run(
            argv,
            shell=False,
            input=prompt,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        raise ContractError(
            "Local LLM command timed out after {}s: {}".format(timeout, cmd)
        ) from exc
    except OSError as exc:
        raise ContractError(
            "Cannot execute local LLM command {!r}: {}".format(cmd, exc)
        ) from exc

    if result.returncode != 0:
        stderr_snippet = (result.stderr or "")[:200]
        raise ContractError(
            "Local LLM command exited with code {}: {}".format(
                result.returncode, stderr_snippet
            )
        )

    return result.stdout


def submit_local(
    payload: Dict[str, Any],
    llm_cmd: Optional[str] = None,
    timeout: int = 120,
) -> Dict[str, Any]:
    """Submit a payload to a locally installed LLM and return parsed JSON.

    This is the local equivalent of ``opencrab.submit()`` but uses a subprocess
    instead of an HTTP POST.
    """
    prompt = build_llm_prompt(payload)
    raw = invoke_local_llm(prompt, llm_cmd=llm_cmd, timeout=timeout)
    return parse_llm_response(raw)
