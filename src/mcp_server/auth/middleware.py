from __future__ import annotations

import json
import logging
import time
from typing import Any

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from src.mcp_server.auth.api_key_manager import (
    get_rate_limiter,
    hash_api_key,
    validate_api_key,
)
from src.mcp_server.auth.settings import (
    API_KEY_HEADER,
    AUTH_HEADER,
    BEARER_PREFIX,
    PUBLIC_PATHS,
    get_api_key_hashes,
    get_auth_enabled,
)

logger = logging.getLogger(__name__)


def _extract_api_key(request: Request) -> str | None:
    """Extract API key from Authorization header or X-API-Key header."""
    auth_header = request.headers.get(AUTH_HEADER)
    if auth_header and auth_header.startswith(BEARER_PREFIX):
        return auth_header[len(BEARER_PREFIX):]

    api_key_header = request.headers.get(API_KEY_HEADER)
    if api_key_header:
        return api_key_header

    return None


def _error_response(status_code: int, error: str, message: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "error": error,
            "message": message,
            "timestamp": time.time(),
        },
    )


class APIKeyAuthMiddleware(BaseHTTPMiddleware):
    """ASGI middleware that enforces API key authentication on all non-public routes."""

    async def dispatch(self, request: Request, call_next: Any) -> Response:
        if not get_auth_enabled():
            return await call_next(request)

        if request.url.path in PUBLIC_PATHS:
            return await call_next(request)

        if not get_api_key_hashes():
            logger.warning(
                "Auth enabled but no API key hashes configured — "
                "set MCP_API_KEY_HASHES or disable auth with MCP_AUTH_ENABLED=false"
            )
            return _error_response(
                500,
                "server_misconfigured",
                "Authentication is enabled but no API keys are configured.",
            )

        api_key = _extract_api_key(request)
        if not api_key:
            logger.info(
                "Rejected request: missing API key",
                extra={"path": request.url.path, "client": request.client.host if request.client else "unknown"},
            )
            return _error_response(
                401,
                "unauthorized",
                "API key required. Provide via 'Authorization: Bearer <key>' "
                "or 'X-API-Key: <key>' header.",
            )

        if not validate_api_key(api_key):
            logger.warning(
                "Rejected request: invalid API key",
                extra={"path": request.url.path, "client": request.client.host if request.client else "unknown"},
            )
            return _error_response(403, "forbidden", "Invalid API key.")

        key_hash = hash_api_key(api_key)
        rate_limiter = get_rate_limiter()
        if not rate_limiter.is_allowed(key_hash):
            logger.warning(
                "Rate limit exceeded",
                extra={"key_hash_prefix": key_hash[:8], "path": request.url.path},
            )
            return _error_response(429, "rate_limit_exceeded", "Too many requests. Try again later.")

        request.state.api_key_hash = key_hash
        request.state.authenticated = True

        response = await call_next(request)

        remaining = rate_limiter.get_remaining(key_hash)
        if remaining >= 0:
            response.headers["X-RateLimit-Remaining"] = str(remaining)

        return response
