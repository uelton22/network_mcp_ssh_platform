from __future__ import annotations

from pathlib import Path

from src.parsers.engine import ParsingEngine


def test_parsing_engine_no_template():
    engine = ParsingEngine()
    result = engine.parse("some output", "huawei", "nonexistent_command")
    assert result == []


def test_parsing_engine_uses_ttp_when_available(tmp_path: Path):
    vendor_dir = tmp_path / "huawei" / "templates"
    vendor_dir.mkdir(parents=True)
    ttp_file = vendor_dir / "interfaces_brief.ttp"
    ttp_file.write_text("{{ name }}  {{ status }}")

    engine = ParsingEngine(templates_base_dir=tmp_path)
    result = engine.parse("GE0/0/1  up", "huawei", "interfaces_brief")
    assert isinstance(result, list)
    assert len(result) > 0


def test_parsing_engine_returns_list():
    engine = ParsingEngine()
    result = engine.parse("any output", "datacom", "some_command")
    assert isinstance(result, list)
