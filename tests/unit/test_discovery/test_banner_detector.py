from __future__ import annotations

import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.discovery.banner_detector import bulk_detect_banners, detect_vendor_by_banner


def _make_mock_connection(banner: bytes):
    """Create mock reader/writer pair for asyncio.open_connection."""
    mock_reader = AsyncMock()
    mock_reader.readline = AsyncMock(return_value=banner)
    mock_writer = MagicMock()
    mock_writer.close = MagicMock()
    mock_writer.wait_closed = AsyncMock()
    return mock_reader, mock_writer


@pytest.mark.asyncio
async def test_detect_huawei_banner():
    reader, writer = _make_mock_connection(b"SSH-2.0-HUAWEI-1.0\r\n")

    with patch(
        "src.discovery.banner_detector.asyncio.open_connection",
        new_callable=AsyncMock,
        return_value=(reader, writer),
    ):
        result = await detect_vendor_by_banner("10.0.0.1")
        assert result == "huawei"


@pytest.mark.asyncio
async def test_detect_datacom_banner():
    reader, writer = _make_mock_connection(b"SSH-2.0-DCNOS-5.2\r\n")

    with patch(
        "src.discovery.banner_detector.asyncio.open_connection",
        new_callable=AsyncMock,
        return_value=(reader, writer),
    ):
        result = await detect_vendor_by_banner("10.0.0.2")
        assert result == "datacom"


@pytest.mark.asyncio
async def test_detect_datacom_openssh_banner():
    reader, writer = _make_mock_connection(b"SSH-2.0-OpenSSH_8.9\r\n")

    with patch(
        "src.discovery.banner_detector.asyncio.open_connection",
        new_callable=AsyncMock,
        return_value=(reader, writer),
    ):
        result = await detect_vendor_by_banner("10.0.0.3")
        assert result == "datacom"


@pytest.mark.asyncio
async def test_detect_unknown_banner():
    reader, writer = _make_mock_connection(b"SSH-2.0-dropbear_2022.83\r\n")

    with patch(
        "src.discovery.banner_detector.asyncio.open_connection",
        new_callable=AsyncMock,
        return_value=(reader, writer),
    ):
        result = await detect_vendor_by_banner("10.0.0.3")
        assert result is None


@pytest.mark.asyncio
async def test_detect_connection_refused():
    with patch(
        "src.discovery.banner_detector.asyncio.open_connection",
        side_effect=ConnectionRefusedError,
    ):
        result = await detect_vendor_by_banner("10.0.0.4")
        assert result is None


@pytest.mark.asyncio
async def test_detect_timeout():
    with patch(
        "src.discovery.banner_detector.asyncio.open_connection",
        side_effect=asyncio.TimeoutError,
    ):
        result = await detect_vendor_by_banner("10.0.0.5")
        assert result is None


@pytest.mark.asyncio
async def test_detect_os_error():
    with patch(
        "src.discovery.banner_detector.asyncio.open_connection",
        side_effect=OSError("Network unreachable"),
    ):
        result = await detect_vendor_by_banner("10.0.0.6")
        assert result is None


@pytest.mark.asyncio
async def test_detect_custom_port():
    reader, writer = _make_mock_connection(b"SSH-2.0-HUAWEI-1.0\r\n")

    with patch(
        "src.discovery.banner_detector.asyncio.open_connection",
        new_callable=AsyncMock,
        return_value=(reader, writer),
    ) as mock_conn:
        result = await detect_vendor_by_banner("10.0.0.1", port=2222)
        assert result == "huawei"
        mock_conn.assert_awaited_once_with("10.0.0.1", 2222)


@pytest.mark.asyncio
async def test_bulk_detect_banners():
    async def _mock_detect(host, port=22, timeout=3.0):
        mapping = {"10.0.0.1": "huawei", "10.0.0.2": "datacom", "10.0.0.3": None}
        return mapping.get(host)

    with patch(
        "src.discovery.banner_detector.detect_vendor_by_banner",
        side_effect=_mock_detect,
    ):
        hosts = ["10.0.0.1", "10.0.0.2", "10.0.0.3"]
        results = await bulk_detect_banners(hosts)
        assert results["10.0.0.1"] == "huawei"
        assert results["10.0.0.2"] == "datacom"
        assert results["10.0.0.3"] is None
