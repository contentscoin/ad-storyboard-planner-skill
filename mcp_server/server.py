"""Minimal MCP server implementing JSON-RPC 2.0 over stdio.

Reads one JSON object per line from stdin and writes JSON responses to stdout.
No external dependencies -- uses only stdlib json, sys, and logging.
"""

from __future__ import annotations

import json
import logging
import sys
from typing import Any, Dict, Optional

from .tools import TOOL_DEFINITIONS, TOOL_HANDLERS

logger = logging.getLogger("mcp_server")

SERVER_NAME = "ad-storyboard-planner-mcp"
SERVER_VERSION = "0.2.0"


def _jsonrpc_response(id: Any, result: Any) -> Dict[str, Any]:
    """Build a successful JSON-RPC 2.0 response."""
    return {"jsonrpc": "2.0", "id": id, "result": result}


def _jsonrpc_error(id: Any, code: int, message: str, data: Optional[Any] = None) -> Dict[str, Any]:
    """Build a JSON-RPC 2.0 error response."""
    error: Dict[str, Any] = {"code": code, "message": message}
    if data is not None:
        error["data"] = data
    return {"jsonrpc": "2.0", "id": id, "error": error}


def _handle_initialize(params: Dict[str, Any]) -> Dict[str, Any]:
    """Handle the 'initialize' method."""
    return {
        "protocolVersion": "2024-11-05",
        "capabilities": {
            "tools": {},
        },
        "serverInfo": {
            "name": SERVER_NAME,
            "version": SERVER_VERSION,
        },
    }


def _handle_tools_list(params: Dict[str, Any]) -> Dict[str, Any]:
    """Handle the 'tools/list' method."""
    return {"tools": TOOL_DEFINITIONS}


def _handle_tools_call(params: Dict[str, Any]) -> Dict[str, Any]:
    """Handle the 'tools/call' method."""
    tool_name = params.get("name", "")
    arguments = params.get("arguments", {})

    handler = TOOL_HANDLERS.get(tool_name)
    if handler is None:
        return {
            "content": [
                {"type": "text", "text": f"Unknown tool: {tool_name}"}
            ],
            "isError": True,
        }

    try:
        result = handler(arguments)
        # Convert result to text content
        if isinstance(result, str):
            text = result
        else:
            text = json.dumps(result, ensure_ascii=False, indent=2)
        return {
            "content": [
                {"type": "text", "text": text}
            ],
            "isError": False,
        }
    except Exception as exc:
        logger.exception("Tool %s raised an exception", tool_name)
        return {
            "content": [
                {"type": "text", "text": f"Error: {exc}"}
            ],
            "isError": True,
        }


# Map JSON-RPC method names to handler functions.
_METHOD_HANDLERS = {
    "initialize": _handle_initialize,
    "tools/list": _handle_tools_list,
    "tools/call": _handle_tools_call,
}

# Notification methods that don't require a response.
_NOTIFICATIONS = {"notifications/initialized", "notifications/cancelled"}


def _process_message(message: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Process a single JSON-RPC message and return a response (or None for notifications)."""
    method = message.get("method", "")
    msg_id = message.get("id")
    params = message.get("params", {})

    # Notifications have no id and don't expect a response.
    if msg_id is None or method in _NOTIFICATIONS:
        return None

    handler = _METHOD_HANDLERS.get(method)
    if handler is None:
        return _jsonrpc_error(msg_id, -32601, f"Method not found: {method}")

    try:
        result = handler(params)
        return _jsonrpc_response(msg_id, result)
    except Exception as exc:
        logger.exception("Error handling method %s", method)
        return _jsonrpc_error(msg_id, -32603, str(exc))


def main() -> None:
    """Run the MCP server, reading JSON-RPC from stdin and writing to stdout."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
        stream=sys.stderr,
    )
    logger.info("Starting %s v%s", SERVER_NAME, SERVER_VERSION)

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue

        try:
            message = json.loads(line)
        except json.JSONDecodeError as exc:
            error_resp = _jsonrpc_error(None, -32700, f"Parse error: {exc}")
            sys.stdout.write(json.dumps(error_resp) + "\n")
            sys.stdout.flush()
            continue

        response = _process_message(message)
        if response is not None:
            sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
            sys.stdout.flush()

    logger.info("Stdin closed, shutting down.")
