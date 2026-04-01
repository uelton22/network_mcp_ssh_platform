from __future__ import annotations

import re

COMMAND_TIMEOUTS: dict[str, float] = {
    "default": 30.0,
    "show_route": 60.0,
    "show_bgp": 60.0,
    "display_bgp": 60.0,
    "display_ip_routing": 60.0,
    "show_ldp": 90.0,
    "show_mpls": 90.0,
    "show_running_config": 60.0,
    "config": 45.0,
    "save": 60.0,
    "ping": 30.0,
    "traceroute": 60.0,
    "display_mac": 45.0,
    "show_mac": 45.0,
}

CATEGORY_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"^(display|show)\s+bgp", re.IGNORECASE), "show_bgp"),
    (re.compile(r"^display\s+ip\s+routing", re.IGNORECASE), "display_ip_routing"),
    (re.compile(r"^show\s+(ip\s+)?route", re.IGNORECASE), "show_route"),
    (re.compile(r"^(display|show)\s+mpls\s+ldp", re.IGNORECASE), "show_ldp"),
    (re.compile(r"^(display|show)\s+mpls\s+l2vpn", re.IGNORECASE), "show_mpls"),
    (re.compile(r"^show\s+running-config", re.IGNORECASE), "show_running_config"),
    (re.compile(r"^(display|show)\s+mac", re.IGNORECASE), "display_mac"),
    (re.compile(r"^ping\s+", re.IGNORECASE), "ping"),
    (re.compile(r"^traceroute\s+", re.IGNORECASE), "traceroute"),
    (re.compile(r"^save\b", re.IGNORECASE), "save"),
    (re.compile(r"^(system-view|config)", re.IGNORECASE), "config"),
    (re.compile(r"^commit\b", re.IGNORECASE), "config"),
]


class TimeoutManager:
    def __init__(self, overrides: dict[str, float] | None = None) -> None:
        self._timeouts = dict(COMMAND_TIMEOUTS)
        if overrides:
            self._timeouts.update(overrides)

    def get_timeout(self, command: str) -> float:
        for pattern, category in CATEGORY_PATTERNS:
            if pattern.search(command.strip()):
                return self._timeouts.get(category, self._timeouts["default"])
        return self._timeouts["default"]
