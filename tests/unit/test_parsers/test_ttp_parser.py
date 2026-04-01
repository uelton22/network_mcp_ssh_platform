from __future__ import annotations

from src.parsers.ttp_parser import TTPParser


def test_parse_simple_template():
    parser = TTPParser()
    raw = "Interface GE0/0/1 is up, protocol is up"
    template = "Interface {{ name }} is {{ status }}, protocol is {{ protocol }}"
    result = parser.parse(raw, template)
    assert len(result) > 0
    assert result[0]["name"] == "GE0/0/1"
    assert result[0]["status"] == "up"
    assert result[0]["protocol"] == "up"


def test_parse_multiline():
    parser = TTPParser()
    raw = """GE0/0/1  up  up  1000
GE0/0/2  down  down  100"""
    template = """<group name="interfaces">
{{ name }}  {{ admin_status }}  {{ oper_status }}  {{ speed }}
</group>"""
    result = parser.parse(raw, template)
    assert len(result) > 0


def test_parse_empty_output():
    parser = TTPParser()
    result = parser.parse("", "{{ name }}")
    assert isinstance(result, list)


def test_parse_no_match():
    parser = TTPParser()
    raw = "completely unrelated text"
    template = "Interface {{ name }} status {{ status }}"
    result = parser.parse(raw, template)
    assert isinstance(result, list)
