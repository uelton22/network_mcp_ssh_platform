from __future__ import annotations


class CommandRegistry:
    """Manages CLI command templates for a vendor driver."""

    def __init__(self, commands: dict[str, str]) -> None:
        self._commands = commands

    def get(self, key: str, **kwargs: str) -> str:
        """Get a CLI command by key, formatting with optional parameters."""
        template = self._commands.get(key)
        if template is None:
            raise KeyError(f"Unknown command key: {key}")
        if kwargs:
            return template.format(**kwargs)
        return template

    def has(self, key: str) -> bool:
        return key in self._commands

    @property
    def keys(self) -> list[str]:
        return list(self._commands.keys())
