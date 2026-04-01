from __future__ import annotations

import os


def get_auth_enabled() -> bool:
    return os.getenv("MCP_AUTH_ENABLED", "true").lower() in ("true", "1", "yes")


def get_api_key_hashes() -> list[str]:
    """Return list of SHA-256 hashes of valid API keys from env."""
    raw = os.getenv("MCP_API_KEY_HASHES", "")
    if not raw.strip():
        return []
    return [h.strip() for h in raw.split(",") if h.strip()]


def get_rate_limit_rpm() -> int:
    return int(os.getenv("MCP_AUTH_RATE_LIMIT_RPM", "0"))


def get_rate_limit_redis_url() -> str:
    return os.getenv("REDIS_URL", "redis://redis:6379")


PUBLIC_PATHS: set[str] = {"/health", "/healthz", "/ready", "/readyz"}

API_KEY_PREFIX = "ndt_"

API_KEY_HEADER = "X-API-Key"
AUTH_HEADER = "Authorization"
BEARER_PREFIX = "Bearer "
