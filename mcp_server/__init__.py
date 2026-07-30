"""MCP (Model Context Protocol) server for storyboard_kit.

Exposes storyboard_kit functions as MCP tools via JSON-RPC 2.0 over stdio.
No external dependencies required -- uses stdlib json, sys, and logging only.
"""

from __future__ import annotations

from .server import main

__all__ = ["main"]
