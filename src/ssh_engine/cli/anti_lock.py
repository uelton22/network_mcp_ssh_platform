from __future__ import annotations

import re

INTERACTIVE_PROMPTS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"Continue\?\s*\[Y/N\]", re.IGNORECASE), "Y"),
    (re.compile(r"Are you sure\?", re.IGNORECASE), "Y"),
    (re.compile(r"Proceed\?\s*\[no,yes\]", re.IGNORECASE), "yes"),
    (re.compile(r"\[yes/no\]", re.IGNORECASE), "yes"),
    (re.compile(r"save.*\[Y/N\]", re.IGNORECASE), "Y"),
    (re.compile(r"overwrite.*\[Y/N\]", re.IGNORECASE), "Y"),
    (re.compile(r"\[confirm\]", re.IGNORECASE), ""),
]


class AntiLockHandler:
    def check_interactive_prompt(self, output: str) -> str | None:
        """Return response if interactive prompt detected, else None."""
        for pattern, response in INTERACTIVE_PROMPTS:
            if pattern.search(output):
                return response
        return None
