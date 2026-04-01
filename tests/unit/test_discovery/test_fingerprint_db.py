from __future__ import annotations

from src.discovery.fingerprint_db import (
    BANNER_FINGERPRINTS,
    PROMPT_FINGERPRINTS,
    match_banner,
    match_prompt,
)


def test_match_banner_huawei():
    assert match_banner("SSH-2.0-HUAWEI-1.0") == "huawei"


def test_match_banner_huawei_case_insensitive():
    assert match_banner("SSH-2.0-huawei-1.0") == "huawei"


def test_match_banner_datacom_dcnos():
    assert match_banner("SSH-2.0-DCNOS-5.2") == "datacom"


def test_match_banner_datacom_dmos():
    assert match_banner("SSH-2.0-DmOS-4.0") == "datacom"


def test_match_banner_datacom_openssh():
    assert match_banner("SSH-2.0-OpenSSH_8.9p1") == "datacom"
    assert match_banner("SSH-2.0-OpenSSH_8.8") == "datacom"


def test_match_banner_unknown():
    assert match_banner("SSH-2.0-dropbear_2022.83") is None


def test_match_banner_empty():
    assert match_banner("") is None


def test_match_prompt_huawei_user_mode():
    assert match_prompt("<Huawei>") == "huawei"
    assert match_prompt("<core-router-01>") == "huawei"


def test_match_prompt_huawei_config_mode():
    assert match_prompt("[Huawei]") == "huawei"
    assert match_prompt("[core-router-01]") == "huawei"


def test_match_prompt_datacom():
    assert match_prompt("hostname#") == "datacom"
    assert match_prompt("core-router-01#") == "datacom"


def test_match_prompt_datacom_config():
    assert match_prompt("hostname(config)#") == "datacom"


def test_match_prompt_unknown():
    assert match_prompt("some random text") is None


def test_match_prompt_empty():
    assert match_prompt("") is None


def test_banner_fingerprints_not_empty():
    assert len(BANNER_FINGERPRINTS) > 0


def test_prompt_fingerprints_not_empty():
    assert len(PROMPT_FINGERPRINTS) > 0
