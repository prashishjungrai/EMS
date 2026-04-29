"""Global error handler middleware."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from loguru import logger


def add_error_handler(app: FastAPI) -> None:
    """Register a global exception handler that catches unhandled errors."""

    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        logger.error(f"Unhandled exception on {request.method} {request.url}: {exc}")
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
        )
