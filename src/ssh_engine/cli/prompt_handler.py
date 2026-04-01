from __future__ import annotations

import re

VENDOR_PROMPTS: dict[str, list[re.Pattern[str]]] = {
    "huawei": [
        re.compile(r"<[\w\-\.]+>\s*$"),
        re.compile(r"\[[\w\-\.~]+\]\s*$"),
    ],
    "datacom": [
        re.compile(r"[\w\-\.]+#\s*$"),
        re.compile(r"[\w\-\.]+\([\w\-]+\)#\s*$"),
    ],
}

CONFIG_MODE_PATTERNS: dict[str, re.Pattern[str]] = {
    "huawei": re.compile(r"\[[\w\-\.~]+\]\s*$"),
    "datacom": re.compile(r"[\w\-\.]+\([\w\-]+\)#\s*$"),
}


class PromptHandler:
    def detect_vendor_from_prompt(self, output: str) -> str | None:
        last_line = output.strip().splitlines()[-1] if output.strip() else ""
        for vendor, patterns in VENDOR_PROMPTS.items():
            for pattern in patterns:
                if pattern.search(last_line):
                    return vendor
        return None

    def is_config_mode(self, output: str, vendor: str) -> bool:
        pattern = CONFIG_MODE_PATTERNS.get(vendor)
        if pattern is None:
            return False
        last_line = output.strip().splitlines()[-1] if output.strip() else ""
        return bool(pattern.search(last_line))

    def matches_prompt(self, output: str, vendor: str) -> bool:
        patterns = VENDOR_PROMPTS.get(vendor, [])
        last_line = output.strip().splitlines()[-1] if output.strip() else ""
        return any(p.search(last_line) for p in patterns)
