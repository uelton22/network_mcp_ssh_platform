from __future__ import annotations

import pytest

from src.mcp_server.output_limiter import DEFAULT_MAX_ITEMS, truncate_output


class TestTruncateOutput:
    def test_small_list_not_truncated(self) -> None:
        items = [{"id": i} for i in range(10)]
        result = truncate_output(items, data_key="entries")
        assert result["truncated"] is False
        assert result["total_count"] == 10
        assert len(result["entries"]) == 10
        assert "message" not in result

    def test_large_list_truncated(self) -> None:
        items = [{"id": i} for i in range(500)]
        result = truncate_output(items, data_key="entries")
        assert result["truncated"] is True
        assert result["total_count"] == 500
        assert result["returned_count"] == DEFAULT_MAX_ITEMS
        assert len(result["entries"]) == DEFAULT_MAX_ITEMS
        assert "message" in result
        assert "200" in result["message"]
        assert "500" in result["message"]

    def test_custom_limit(self) -> None:
        items = [{"id": i} for i in range(100)]
        result = truncate_output(items, limit=25, data_key="entries")
        assert result["truncated"] is True
        assert result["total_count"] == 100
        assert result["returned_count"] == 25
        assert len(result["entries"]) == 25

    def test_limit_equal_to_items(self) -> None:
        items = [{"id": i} for i in range(50)]
        result = truncate_output(items, limit=50, data_key="entries")
        assert result["truncated"] is False
        assert result["total_count"] == 50
        assert len(result["entries"]) == 50

    def test_empty_list(self) -> None:
        result = truncate_output([], data_key="entries")
        assert result["truncated"] is False
        assert result["total_count"] == 0
        assert result["entries"] == []

    def test_extra_fields_included(self) -> None:
        items = [{"id": 1}]
        result = truncate_output(
            items, data_key="entries", extra={"device": "10.0.0.1", "vrf": "default"},
        )
        assert result["device"] == "10.0.0.1"
        assert result["vrf"] == "default"
        assert result["entries"] == [{"id": 1}]

    def test_extra_fields_in_truncated_result(self) -> None:
        items = [{"id": i} for i in range(50)]
        result = truncate_output(
            items, limit=5, data_key="mac_entries", extra={"device": "router-1"},
        )
        assert result["device"] == "router-1"
        assert result["truncated"] is True
        assert len(result["mac_entries"]) == 5

    def test_default_max_items_value(self) -> None:
        assert DEFAULT_MAX_ITEMS == 200

    @pytest.mark.parametrize("data_key", ["mac_entries", "routes", "arp_entries", "interfaces"])
    def test_various_data_keys(self, data_key: str) -> None:
        items = [{"id": 1}, {"id": 2}]
        result = truncate_output(items, data_key=data_key)
        assert data_key in result
        assert len(result[data_key]) == 2
