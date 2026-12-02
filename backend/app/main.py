"""Application entry point: builds the FastAPI app."""

from fastapi import FastAPI

API_PREFIX = "/api"


def create_app() -> FastAPI:
    app = FastAPI(
        title="FitApp API",
        description="REST API for planning workouts and tracking progress.",
        version="0.1.0",
    )

    @app.get(f"{API_PREFIX}/health", tags=["system"], summary="Health check")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
