"""FastAPI HTTP server exposing storyboard_kit functions as REST endpoints.

This subpackage is only importable when the ``server`` extra is installed
(fastapi, uvicorn, pydantic).
"""

from __future__ import annotations

from .app import app, create_app, main

__all__ = ["app", "create_app", "main"]
