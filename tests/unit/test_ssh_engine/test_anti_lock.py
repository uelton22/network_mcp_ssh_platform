from __future__ import annotations

from src.ssh_engine.cli.anti_lock import AntiLockHandler


def test_detect_continue_prompt():
    handler = AntiLockHandler()
    result = handler.check_interactive_prompt("Continue? [Y/N]:")
    assert result is not None
    assert result == "Y"


def test_detect_proceed_prompt():
    handler = AntiLockHandler()
    result = handler.check_interactive_prompt("Proceed? [no,yes]")
    assert result is not None
    assert result == "yes"


def test_detect_are_you_sure():
    handler = AntiLockHandler()
    result = handler.check_interactive_prompt("Are you sure?")
    assert result is not None
    assert result == "Y"


def test_detect_yes_no():
    handler = AntiLockHandler()
    result = handler.check_interactive_prompt("Do something [yes/no]")
    assert result is not None
    assert result == "yes"


def test_detect_confirm():
    handler = AntiLockHandler()
    result = handler.check_interactive_prompt("Press enter [confirm]")
    assert result is not None
    assert result == ""


def test_no_interactive_prompt():
    handler = AntiLockHandler()
    result = handler.check_interactive_prompt("GE0/0/1 is up")
    assert result is None


def test_no_interactive_prompt_empty():
    handler = AntiLockHandler()
    result = handler.check_interactive_prompt("")
    assert result is None
