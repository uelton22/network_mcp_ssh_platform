from __future__ import annotations

from pathlib import Path

from src.parsers.engine import ParsingEngine

_engine = ParsingEngine(templates_base_dir=Path(__file__).parent.parent)


def parse_huawei_output(command_key: str, raw_output: str) -> list[dict]:
    """Parse Huawei CLI output using the appropriate template."""
    return _engine.parse(raw_output, "huawei", command_key)
