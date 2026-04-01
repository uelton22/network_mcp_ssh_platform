from __future__ import annotations

from pathlib import Path

from ttp import ttp


class TTPParser:
    def __init__(self, templates_dir: Path | None = None) -> None:
        self._templates_dir = templates_dir

    def parse(self, raw_output: str, template: str) -> list[dict]:
        """Parse raw CLI output using a TTP template string."""
        parser = ttp(data=raw_output, template=template)
        parser.parse()
        results = parser.result()
        if results and results[0]:
            return results[0] if isinstance(results[0], list) else [results[0]]
        return []

    def parse_file(self, raw_output: str, template_path: Path) -> list[dict]:
        """Parse using a TTP template from a file."""
        template_content = template_path.read_text()
        return self.parse(raw_output, template_content)
