from __future__ import annotations
import time
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from src.infrastructure.prometheus_metrics import (
    HTTP_REQUEST_DURATION_SECONDS,
    HTTP_REQUESTS_TOTAL,
)

EXCLUDED_PATHS = frozenset({"/metrics", "/health"})


class MetricsMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        if request.url.path in EXCLUDED_PATHS:
            return await call_next(request)

        started = time.perf_counter()
        response = await call_next(request)
        duration = time.perf_counter() - started
        path_template = self._resolve_path_template(request)
        labels = (request.method, path_template, str(response.status_code))
        HTTP_REQUESTS_TOTAL.labels(*labels).inc()
        HTTP_REQUEST_DURATION_SECONDS.labels(
            request.method, path_template
        ).observe(duration)
        return response

    @staticmethod
    def _resolve_path_template(request: Request) -> str:
        route = request.scope.get("route")
        path_format = getattr(route, "path_format", None)
        if path_format:
            return path_format
        return request.url.path
