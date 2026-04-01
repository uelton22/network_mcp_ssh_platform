from __future__ import annotations

import hashlib
import hmac
import secrets
import time

from src.mcp_server.auth.settings import (
    API_KEY_PREFIX,
    get_api_key_hashes,
    get_rate_limit_redis_url,
    get_rate_limit_rpm,
)


def generate_api_key() -> str:
    """Generate a cryptographically secure API key with prefix."""
    random_part = secrets.token_urlsafe(32)
    return f"{API_KEY_PREFIX}{random_part}"


def hash_api_key(api_key: str) -> str:
    """Hash an API key using SHA-256 for secure storage."""
    return hashlib.sha256(api_key.encode("utf-8")).hexdigest()


def validate_api_key(api_key: str) -> bool:
    """Validate an API key against stored hashes using constant-time comparison."""
    if not api_key:
        return False

    allowed_hashes = get_api_key_hashes()
    if not allowed_hashes:
        return False

    candidate_hash = hash_api_key(api_key)
    return any(
        hmac.compare_digest(candidate_hash, stored_hash)
        for stored_hash in allowed_hashes
    )


class RateLimiter:
    """In-memory sliding-window rate limiter with optional Redis backend."""

    def __init__(self) -> None:
        self._buckets: dict[str, list[float]] = {}
        self._rpm = get_rate_limit_rpm()

    @property
    def enabled(self) -> bool:
        return self._rpm > 0

    def is_allowed(self, key_hash: str) -> bool:
        if not self.enabled:
            return True

        now = time.monotonic()
        window = 60.0

        if key_hash not in self._buckets:
            self._buckets[key_hash] = []

        bucket = self._buckets[key_hash]
        self._buckets[key_hash] = [t for t in bucket if now - t < window]

        if len(self._buckets[key_hash]) >= self._rpm:
            return False

        self._buckets[key_hash].append(now)
        return True

    def get_remaining(self, key_hash: str) -> int:
        if not self.enabled:
            return -1

        now = time.monotonic()
        window = 60.0

        bucket = self._buckets.get(key_hash, [])
        active = [t for t in bucket if now - t < window]
        return max(0, self._rpm - len(active))


_rate_limiter: RateLimiter | None = None


def get_rate_limiter() -> RateLimiter:
    global _rate_limiter
    if _rate_limiter is None:
        _rate_limiter = RateLimiter()
    return _rate_limiter
