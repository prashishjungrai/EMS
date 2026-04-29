"""Request/response logging middleware."""

import time

from fastapi import FastAPI, Request
from loguru import logger
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response


class LoggingMiddleware(BaseHTTPMiddleware):
    """Logs every incoming request and outgoing response with timing."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        start_time = time.time()

        logger.info(f"→ {request.method} {request.url.path}")

        response = await call_next(request)

        duration_ms = round((time.time() - start_time) * 1000, 2)
        logger.info(
            f"← {request.method} {request.url.path} "
            f"status={response.status_code} duration={duration_ms}ms"
        )

        return response


def add_logging_middleware(app: FastAPI) -> None:
    """Register the logging middleware on the FastAPI app."""
    app.add_middleware(LoggingMiddleware)
