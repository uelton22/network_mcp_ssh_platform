from __future__ import annotations

import re

BANNER_FINGERPRINTS: list[tuple[str, str]] = [
    ("HUAWEI", "huawei"),
    ("Huawei", "huawei"),
    ("VRP", "huawei"),
    ("DCNOS", "datacom"),
    ("DmOS", "datacom"),
    ("Datacom", "datacom"),
    ("DatacomOS", "datacom"),
]

BANNER_REGEX_FINGERPRINTS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"^SSH-2\.0--\s*$"), "huawei"),
    (re.compile(r"^SSH-2\.0-OpenSSH"), "datacom"),
]

PROMPT_FINGERPRINTS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"<[\w\-\.]+>\s*$", re.MULTILINE), "huawei"),
    (re.compile(r"\[[\w\-\.~]+\]\s*$", re.MULTILINE), "huawei"),
    (re.compile(r"[\w\-\.]+(?:\([\w\-]+\))?#\s*$", re.MULTILINE), "datacom"),
]

VENDOR_PROBE_COMMANDS: list[tuple[str, str, str]] = [
    ("display version", "Huawei", "huawei"),
    ("display version", "VRP", "huawei"),
    ("display version", "Versatile Routing Platform", "huawei"),
    ("show platform", "DmOS", "datacom"),
    ("show platform", "Datacom", "datacom"),
    ("show inventory", "Datacom", "datacom"),
]


def match_banner(banner: str) -> str | None:
    banner_upper = banner.upper()
    for pattern, vendor in BANNER_FINGERPRINTS:
        if pattern.upper() in banner_upper:
            return vendor
    for regex, vendor in BANNER_REGEX_FINGERPRINTS:
        if regex.match(banner):
            return vendor
    return None


def match_prompt(output: str) -> str | None:
    for pattern, vendor in PROMPT_FINGERPRINTS:
        if pattern.search(output):
            return vendor
    return None
