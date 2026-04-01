from __future__ import annotations

import os
from unittest.mock import patch

import pytest

from src.mcp_server.auth.api_key_manager import (
    RateLimiter,
    generate_api_key,
    hash_api_key,
    validate_api_key,
)
from src.mcp_server.auth.settings import API_KEY_PREFIX, get_api_key_hashes, get_auth_enabled


class TestAPIKeyGeneration:
    def test_generate_key_has_prefix(self):
        key = generate_api_key()
        assert key.startswith(API_KEY_PREFIX)

    def test_generate_key_is_unique(self):
        keys = {generate_api_key() for _ in range(100)}
        assert len(keys) == 100

    def test_generate_key_minimum_length(self):
        key = generate_api_key()
        assert len(key) >= 40


class TestAPIKeyHashing:
    def test_hash_is_deterministic(self):
        key = "ndt_test_key_12345"
        assert hash_api_key(key) == hash_api_key(key)

    def test_hash_is_hex_string(self):
        h = hash_api_key("ndt_test")
        assert len(h) == 64
        assert all(c in "0123456789abcdef" for c in h)

    def test_different_keys_different_hashes(self):
        h1 = hash_api_key("ndt_key_one")
        h2 = hash_api_key("ndt_key_two")
        assert h1 != h2


class TestAPIKeyValidation:
    def test_valid_key_accepted(self):
        key = generate_api_key()
        key_hash = hash_api_key(key)
        with patch.dict(os.environ, {"MCP_API_KEY_HASHES": key_hash}):
            assert validate_api_key(key) is True

    def test_invalid_key_rejected(self):
        key = generate_api_key()
        key_hash = hash_api_key(key)
        with patch.dict(os.environ, {"MCP_API_KEY_HASHES": key_hash}):
            assert validate_api_key("ndt_wrong_key") is False

    def test_empty_key_rejected(self):
        with patch.dict(os.environ, {"MCP_API_KEY_HASHES": "somehash"}):
            assert validate_api_key("") is False

    def test_no_hashes_configured_rejects_all(self):
        with patch.dict(os.environ, {"MCP_API_KEY_HASHES": ""}):
            assert validate_api_key(generate_api_key()) is False

    def test_multiple_hashes_any_matches(self):
        key1 = generate_api_key()
        key2 = generate_api_key()
        hashes = f"{hash_api_key(key1)},{hash_api_key(key2)}"
        with patch.dict(os.environ, {"MCP_API_KEY_HASHES": hashes}):
            assert validate_api_key(key1) is True
            assert validate_api_key(key2) is True
            assert validate_api_key("ndt_invalid") is False


class TestSettings:
    def test_auth_enabled_default(self):
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("MCP_AUTH_ENABLED", None)
            assert get_auth_enabled() is True

    def test_auth_enabled_false(self):
        with patch.dict(os.environ, {"MCP_AUTH_ENABLED": "false"}):
            assert get_auth_enabled() is False

    def test_auth_enabled_true(self):
        with patch.dict(os.environ, {"MCP_AUTH_ENABLED": "true"}):
            assert get_auth_enabled() is True

    def test_api_key_hashes_empty(self):
        with patch.dict(os.environ, {"MCP_API_KEY_HASHES": ""}):
            assert get_api_key_hashes() == []

    def test_api_key_hashes_single(self):
        with patch.dict(os.environ, {"MCP_API_KEY_HASHES": "abc123"}):
            assert get_api_key_hashes() == ["abc123"]

    def test_api_key_hashes_multiple(self):
        with patch.dict(os.environ, {"MCP_API_KEY_HASHES": "abc,def,ghi"}):
            assert get_api_key_hashes() == ["abc", "def", "ghi"]

    def test_api_key_hashes_whitespace_trimmed(self):
        with patch.dict(os.environ, {"MCP_API_KEY_HASHES": " abc , def "}):
            assert get_api_key_hashes() == ["abc", "def"]


class TestRateLimiter:
    def test_disabled_when_rpm_zero(self):
        with patch.dict(os.environ, {"MCP_AUTH_RATE_LIMIT_RPM": "0"}):
            rl = RateLimiter()
            assert rl.enabled is False
            assert rl.is_allowed("any_key") is True

    def test_allows_within_limit(self):
        with patch.dict(os.environ, {"MCP_AUTH_RATE_LIMIT_RPM": "5"}):
            rl = RateLimiter()
            for _ in range(5):
                assert rl.is_allowed("key1") is True

    def test_blocks_over_limit(self):
        with patch.dict(os.environ, {"MCP_AUTH_RATE_LIMIT_RPM": "3"}):
            rl = RateLimiter()
            for _ in range(3):
                rl.is_allowed("key1")
            assert rl.is_allowed("key1") is False

    def test_different_keys_independent(self):
        with patch.dict(os.environ, {"MCP_AUTH_RATE_LIMIT_RPM": "2"}):
            rl = RateLimiter()
            rl.is_allowed("key1")
            rl.is_allowed("key1")
            assert rl.is_allowed("key1") is False
            assert rl.is_allowed("key2") is True

    def test_remaining_count(self):
        with patch.dict(os.environ, {"MCP_AUTH_RATE_LIMIT_RPM": "5"}):
            rl = RateLimiter()
            assert rl.get_remaining("key1") == 5
            rl.is_allowed("key1")
            rl.is_allowed("key1")
            assert rl.get_remaining("key1") == 3
