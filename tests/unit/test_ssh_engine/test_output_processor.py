from __future__ import annotations

from src.ssh_engine.output.processor import OutputProcessor


def test_remove_ansi_codes():
    proc = OutputProcessor()
    result = proc.remove_ansi_codes("\x1b[32mGreen\x1b[0m text")
    assert result == "Green text"


def test_remove_ansi_codes_no_codes():
    proc = OutputProcessor()
    result = proc.remove_ansi_codes("plain text")
    assert result == "plain text"


def test_remove_command_echo():
    proc = OutputProcessor()
    result = proc.remove_command_echo(
        "display interface brief\nGE0/0/1 up up", "display interface brief"
    )
    assert "display interface brief" not in result
    assert "GE0/0/1" in result


def test_remove_command_echo_no_match():
    proc = OutputProcessor()
    result = proc.remove_command_echo("GE0/0/1 up up\nGE0/0/2 down down", "display version")
    assert "GE0/0/1" in result


def test_clean_pipeline():
    proc = OutputProcessor()
    result = proc.clean(
        "\x1b[32mdisplay version\x1b[0m\nHuawei VRP\n<Huawei>",
        command="display version",
        vendor="huawei",
    )
    assert "Huawei VRP" in result


def test_clean_strips_pager_artifacts():
    proc = OutputProcessor()
    result = proc.clean("line1\n  ---- More ----  \nline2")
    assert "More" not in result
    assert "line1" in result
    assert "line2" in result


def test_clean_normalizes_crlf():
    proc = OutputProcessor()
    result = proc.clean("line1\r\nline2\r\n")
    assert "\r" not in result
    assert "line1" in result
    assert "line2" in result
