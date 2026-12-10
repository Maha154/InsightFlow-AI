"""Initial FastAPI entry point for InsightFlow AI."""

from fastapi import FastAPI

app = FastAPI(
    title="InsightFlow AI API",
    description="API for data profiling, cleaning, analysis, and visualization.",
    version="0.1.0",
)


@app.get("/health")
def health_check() -> dict[str, str]:
    """Simple endpoint to confirm that the API is running."""
    return {"status": "ok", "project": "InsightFlow AI"}
