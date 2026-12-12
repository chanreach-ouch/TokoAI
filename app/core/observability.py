"""Bounded, privacy-preserving JSON logs. Raw messages and exception text are omitted."""

from collections import Counter
from datetime import datetime, timezone
import json
import logging
import re
import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware

HTTP_COUNTS = Counter()
PAYMENT_ACTION_FAILURES = Counter()
EVENTS = {
    "request_completed",
    "request_failed",
    "authorization_denied",
    "worker_started",
    "worker_stopped",
    "job_failed",
    "job_completed",
}


class SafeJSONFormatter(logging.Formatter):
    def format(self, record):
        event = getattr(record, "safe_event", "library_event")
        if record.name == "arq.worker" and record.levelno >= logging.ERROR:
            event = "job_failed"
        data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "event": event if event in EVENTS else "library_event",
        }
        for field in (
            "request_id",
            "method",
            "route",
            "status",
            "duration_ms",
            "error_type",
        ):
            value = getattr(record, field, None)
            if isinstance(value, (int, float)):
                data[field] = value
            elif (
                isinstance(value, str)
                and len(value) <= 160
                and re.fullmatch(r"[A-Za-z0-9_{}:/.-]+", value)
            ):
                data[field] = value
        return json.dumps(data, separators=(",", ":"))


def configure_logging():
    handler = logging.StreamHandler()
    handler.setFormatter(SafeJSONFormatter())
    logging.getLogger().handlers = [handler]
    logging.getLogger().setLevel(logging.INFO)
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access", "arq.worker"):
        logger = logging.getLogger(name)
        logger.handlers = []
        logger.propagate = True


class RequestObservability(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        started = time.monotonic()
        request_id = str(uuid.uuid4())
        try:
            response = await call_next(request)
        except Exception as exc:
            HTTP_COUNTS[500] += 1
            logging.getLogger(__name__).error(
                "request_failed",
                extra={
                    "safe_event": "request_failed",
                    "request_id": request_id,
                    "error_type": type(exc).__name__,
                },
            )
            raise
        status = response.status_code
        HTTP_COUNTS[status] += 1
        route = getattr(request.scope.get("route"), "path", "unmatched")
        if status >= 400 and request.url.path.endswith("/confirm-payment"):
            PAYMENT_ACTION_FAILURES[status] += 1
        event = "authorization_denied" if status in {401, 403} else "request_completed"
        logging.getLogger(__name__).info(
            event,
            extra={
                "safe_event": event,
                "request_id": request_id,
                "method": request.method,
                "route": route,
                "status": status,
                "duration_ms": round((time.monotonic() - started) * 1000, 2),
            },
        )
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        if request.url.path.startswith("/api/"):
            response.headers.setdefault("Cache-Control", "no-store")
            response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'; base-uri 'none'"
        return response
