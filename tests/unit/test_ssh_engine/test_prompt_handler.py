from __future__ import annotations

from src.ssh_engine.cli.prompt_handler import PromptHandler


def test_detect_huawei_prompt():
    handler = PromptHandler()
    assert handler.detect_vendor_from_prompt("<core-router-01>") == "huawei"


def test_detect_huawei_prompt_config():
    handler = PromptHandler()
    assert handler.detect_vendor_from_prompt("[core-router-01]") == "huawei"


def test_detect_datacom_prompt():
    handler = PromptHandler()
    assert handler.detect_vendor_from_prompt("switch-01#") == "datacom"


def test_detect_datacom_config_prompt():
    handler = PromptHandler()
    assert handler.detect_vendor_from_prompt("switch-01(config)#") == "datacom"


def test_detect_unknown_prompt():
    handler = PromptHandler()
    assert handler.detect_vendor_from_prompt("random text") is None


def test_detect_empty_prompt():
    handler = PromptHandler()
    assert handler.detect_vendor_from_prompt("") is None


def test_is_config_mode_huawei():
    handler = PromptHandler()
    assert handler.is_config_mode("[Huawei]", "huawei") is True
    assert handler.is_config_mode("<Huawei>", "huawei") is False


def test_is_config_mode_datacom():
    handler = PromptHandler()
    assert handler.is_config_mode("switch-01(config)#", "datacom") is True
    assert handler.is_config_mode("switch-01#", "datacom") is False


def test_is_config_mode_unknown_vendor():
    handler = PromptHandler()
    assert handler.is_config_mode("[Huawei]", "cisco") is False


def test_matches_prompt_huawei():
    handler = PromptHandler()
    assert handler.matches_prompt("<Huawei>", "huawei") is True
    assert handler.matches_prompt("[Huawei]", "huawei") is True


def test_matches_prompt_datacom():
    handler = PromptHandler()
    assert handler.matches_prompt("switch-01#", "datacom") is True


def test_matches_prompt_wrong_vendor():
    handler = PromptHandler()
    assert handler.matches_prompt("<Huawei>", "datacom") is False
