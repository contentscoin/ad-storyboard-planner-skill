"""FastAPI application factory and entry point."""

from __future__ import annotations

from fastapi import FastAPI

from .. import __version__
from .routes import router


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    application = FastAPI(
        title="Ad Storyboard Planner API",
        description="REST API for the ad-storyboard-planner skill pipeline",
        version=__version__,
    )
    application.include_router(router)
    return application


app = create_app()


def main() -> None:
    """Entry point for the ad-storyboard-server console script."""
    import uvicorn

    uvicorn.run(
        "storyboard_kit.server:app",
        host="0.0.0.0",
        port=8000,
        log_level="info",
    )


if __name__ == "__main__":
    main()
