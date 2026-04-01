from __future__ import annotations

from io import StringIO
from pathlib import Path

import textfsm


class TextFSMParser:
    def __init__(self, templates_dir: Path | None = None) -> None:
        self._templates_dir = templates_dir

    def parse(self, raw_output: str, template: str) -> list[dict]:
        """Parse raw CLI output using a TextFSM template string."""
        fsm = textfsm.TextFSM(StringIO(template))
        result = fsm.ParseText(raw_output)
        headers = fsm.header
        return [dict(zip(headers, row, strict=False)) for row in result]

    def parse_file(self, raw_output: str, template_path: Path) -> list[dict]:
        """Parse using a TextFSM template from a file."""
        template_content = template_path.read_text()
        return self.parse(raw_output, template_content)
