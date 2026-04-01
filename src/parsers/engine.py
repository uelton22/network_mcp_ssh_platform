from __future__ import annotations

import logging
import re
from pathlib import Path

from src.parsers.textfsm_parser import TextFSMParser
from src.parsers.ttp_parser import TTPParser

logger = logging.getLogger(__name__)

_MULTI_SPACE_RE = re.compile(r" {2,}")


class ParsingEngine:
    """Dispatch parsing to TTP (primary) or TextFSM (fallback)."""

    def __init__(self, templates_base_dir: Path | None = None) -> None:
        self._ttp = TTPParser()
        self._textfsm = TextFSMParser()
        self._base_dir = templates_base_dir or Path("src/drivers")

    def parse(
        self,
        raw_output: str,
        vendor: str,
        command_key: str,
    ) -> list[dict]:
        """Parse CLI output using the best available template.

        Resolution order:
        1. TTP template for vendor/command
        2. TextFSM template for vendor/command
        3. Empty list (no template available)
        """
        ttp_path = self._base_dir / vendor / "templates" / f"{command_key}.ttp"
        if ttp_path.exists():
            try:
                template_text = ttp_path.read_text()
                use_space_collapse = 'method="table"' not in template_text
                normalized = "\n".join(
                    _MULTI_SPACE_RE.sub(" ", line.strip()) if use_space_collapse
                    else line.strip()
                    for line in raw_output.splitlines()
                )
                return self._ttp.parse_file(normalized, ttp_path)
            except Exception:
                logger.warning(
                    "TTP parsing failed for %s/%s, trying TextFSM",
                    vendor,
                    command_key,
                )

        textfsm_path = (
            self._base_dir / vendor / "templates" / f"{command_key}.textfsm"
        )
        if textfsm_path.exists():
            try:
                return self._textfsm.parse_file(raw_output, textfsm_path)
            except Exception:
                logger.warning(
                    "TextFSM parsing failed for %s/%s", vendor, command_key
                )

        logger.warning("No parser template found for %s/%s", vendor, command_key)
        return []
