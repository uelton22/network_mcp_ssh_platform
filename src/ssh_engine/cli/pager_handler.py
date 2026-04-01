from __future__ import annotations

import re

PAGER_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\s*---- More ----\s*"), " "),
    (re.compile(r"\s*--More--\s*"), " "),
    (re.compile(r"\s*-- More --\s*"), " "),
]


class PagerHandler:
    def check_pager(self, output: str) -> str | None:
        """Return the key to send if a pager prompt is detected, else None."""
        for pattern, response in PAGER_PATTERNS:
            if pattern.search(output):
                return response
        return None

    def strip_pager_artifacts(self, text: str) -> str:
        """Remove pager prompt artifacts from output text."""
        for pattern, _ in PAGER_PATTERNS:
            text = pattern.sub("", text)
        return text
