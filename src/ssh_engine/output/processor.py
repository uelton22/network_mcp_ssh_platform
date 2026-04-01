from __future__ import annotations

import re

from src.ssh_engine.cli.pager_handler import PagerHandler
from src.ssh_engine.cli.prompt_handler import VENDOR_PROMPTS

ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]|\x1b\].*?\x07")


class OutputProcessor:
    """Clean raw CLI output removing ANSI codes, command echo, and prompts."""

    def __init__(self) -> None:
        self._pager_handler = PagerHandler()

    def clean(
        self,
        raw_output: str,
        command: str | None = None,
        vendor: str | None = None,
    ) -> str:
        text = self.remove_ansi_codes(raw_output)
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        text = self._pager_handler.strip_pager_artifacts(text)
        if command:
            text = self.remove_command_echo(text, command)
        if vendor:
            text = self.remove_prompt(text, vendor)
        text = self._normalize_whitespace(text)
        return text.strip()

    def remove_ansi_codes(self, text: str) -> str:
        return ANSI_ESCAPE_RE.sub("", text)

    def remove_command_echo(self, text: str, command: str) -> str:
        lines = text.split("\n")
        if lines and command.strip() in lines[0]:
            lines = lines[1:]
        return "\n".join(lines)

    def remove_prompt(self, text: str, vendor: str) -> str:
        patterns = VENDOR_PROMPTS.get(vendor, [])
        if not patterns:
            return text
        lines = text.split("\n")
        while lines:
            last = lines[-1].strip()
            if not last:
                lines.pop()
                continue
            if any(p.search(last) for p in patterns):
                lines.pop()
                break
            break
        return "\n".join(lines)

    @staticmethod
    def _normalize_whitespace(text: str) -> str:
        lines = text.split("\n")
        cleaned = [line.rstrip() for line in lines]
        while cleaned and not cleaned[0]:
            cleaned.pop(0)
        while cleaned and not cleaned[-1]:
            cleaned.pop()
        return "\n".join(cleaned)
