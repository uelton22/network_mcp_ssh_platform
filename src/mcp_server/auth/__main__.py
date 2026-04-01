"""CLI utility for API key management.

Usage:
    python -m src.mcp_server.auth generate-key
    python -m src.mcp_server.auth hash-key <api_key>
    python -m src.mcp_server.auth verify-key <api_key>
"""
from __future__ import annotations

import sys

from src.mcp_server.auth.api_key_manager import (
    generate_api_key,
    hash_api_key,
    validate_api_key,
)


def cmd_generate_key() -> None:
    api_key = generate_api_key()
    key_hash = hash_api_key(api_key)

    print("\n" + "=" * 60)
    print("  NEW API KEY GENERATED")
    print("=" * 60)
    print(f"\n  API Key (give to client — store securely):\n    {api_key}")
    print(f"\n  SHA-256 Hash (add to MCP_API_KEY_HASHES):\n    {key_hash}")
    print("\n  Add to your .env or K8s secret:")
    print(f'    MCP_API_KEY_HASHES="{key_hash}"')
    print("\n  For multiple keys, comma-separate the hashes:")
    print(f'    MCP_API_KEY_HASHES="{key_hash},<other_hash>"')
    print("\n" + "=" * 60 + "\n")


def cmd_hash_key(api_key: str) -> None:
    key_hash = hash_api_key(api_key)
    print(f"SHA-256 hash: {key_hash}")


def cmd_verify_key(api_key: str) -> None:
    if validate_api_key(api_key):
        print("Key is VALID (matches a configured hash).")
    else:
        print("Key is INVALID (no matching hash in MCP_API_KEY_HASHES).")
        sys.exit(1)


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    command = sys.argv[1]

    if command == "generate-key":
        cmd_generate_key()
    elif command == "hash-key":
        if len(sys.argv) < 3:
            print("Usage: python -m src.mcp_server.auth hash-key <api_key>")
            sys.exit(1)
        cmd_hash_key(sys.argv[2])
    elif command == "verify-key":
        if len(sys.argv) < 3:
            print("Usage: python -m src.mcp_server.auth verify-key <api_key>")
            sys.exit(1)
        cmd_verify_key(sys.argv[2])
    else:
        print(f"Unknown command: {command}")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
