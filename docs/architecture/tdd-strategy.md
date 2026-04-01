# TDD Strategy for Network Parsers

> Version: 1.0.0
> Status: Draft
> Last Updated: 2026-03-05

---

## 1. Overview

The platform uses **Test-Driven Development (TDD)** for all CLI output parsers. This is the most critical testing strategy because:

- Parsers are the bridge between raw CLI text and structured data
- Incorrect parsing leads to wrong Digital Twin data
- CLI output formats can vary between firmware versions
- Every vendor/command combination needs explicit validation

---

## 2. TDD Workflow

```
Step 1: Capture CLI Output
    │
    ▼
Step 2: Save as Test Fixture
    │
    ▼
Step 3: Write Failing Test (RED)
    │
    ▼
Step 4: Create TTP Template
    │
    ▼
Step 5: Make Test Pass (GREEN)
    │
    ▼
Step 6: Add Edge Cases
    │
    ▼
Step 7: Refactor if needed
```

---

## 3. Test Fixture Organization

### Directory Structure

```
tests/
├── fixtures/
│   ├── huawei/
│   │   ├── display_interface_brief.txt
│   │   ├── display_interface_brief_empty.txt
│   │   ├── display_interface_brief_single.txt
│   │   ├── display_ospf_peer_brief.txt
│   │   ├── display_ospf_peer_brief_empty.txt
│   │   ├── display_bgp_peer.txt
│   │   ├── display_bgp_peer_single.txt
│   │   ├── display_eth_trunk.txt
│   │   ├── display_mpls_ldp_session.txt
│   │   ├── display_mpls_lsp.txt
│   │   ├── display_lldp_neighbor.txt
│   │   ├── display_lldp_neighbor_brief.txt
│   │   ├── display_ip_routing_table.txt
│   │   ├── display_ip_routing_table_large.txt
│   │   ├── display_arp.txt
│   │   ├── display_mac_address.txt
│   │   ├── display_vlan.txt
│   │   ├── display_vsi.txt
│   │   ├── display_vsi_verbose.txt
│   │   ├── display_mpls_l2vc.txt
│   │   ├── display_mpls_l2vc_brief.txt
│   │   ├── display_ip_vpn_instance.txt
│   │   ├── display_ip_vpn_instance_verbose.txt
│   │   ├── display_version.txt
│   │   ├── display_current_configuration.txt
│   │   ├── display_bfd_session_all.txt
│   │   └── display_vrrp_brief.txt
│   │
│   └── datacom/
│       ├── show_interface_link.txt
│       ├── show_interface_link_empty.txt
│       ├── show_interface_link_single.txt
│       ├── show_interface_detail.txt
│       ├── show_interface_statistics.txt
│       ├── show_interface_utilization.txt
│       ├── show_ip_ospf_neighbor_brief.txt
│       ├── show_ip_ospf_neighbor_brief_empty.txt
│       ├── show_ip_ospf_neighbor_detail.txt
│       ├── show_ip_bgp_summary.txt
│       ├── show_ip_bgp_neighbor_brief.txt
│       ├── show_link_aggregation_brief.txt
│       ├── show_link_aggregation_interfaces.txt
│       ├── show_mpls_ldp_neighbor_brief.txt
│       ├── show_mpls_ldp_database.txt
│       ├── show_mpls_l2vpn_vpls_brief.txt
│       ├── show_mpls_l2vpn_vpls_detail.txt
│       ├── show_mpls_l2vpn_vpws_brief.txt
│       ├── show_mpls_l2vpn_vpws_detail.txt
│       ├── show_lldp_neighbor.txt
│       ├── show_lldp_neighbor_brief.txt
│       ├── show_ip_route.txt
│       ├── show_ip_route_summary.txt
│       ├── show_ip_host_table_brief.txt
│       ├── show_mac_address_table_brief.txt
│       ├── show_vrf.txt
│       ├── show_inventory.txt
│       ├── show_running_config.txt
│       ├── show_spanning_tree_brief.txt
│       └── show_bfd_session_brief.txt
```

### Fixture File Rules

1. **Real output only** — Capture from actual devices or exact documentation samples
2. **Complete output** — Include all lines, no truncation
3. **Clean output** — Remove command echo and trailing prompt
4. **Multiple variations** — Create `_empty`, `_single`, `_many`, `_error` variants
5. **Never modify** — Add new fixtures for new scenarios, never edit existing ones

---

## 4. Test Structure

### Parser Test Example

```python
# tests/unit/test_parsers/test_huawei_parsers.py

import pytest
from pathlib import Path
from src.drivers.huawei.parsers import HuaweiParser

FIXTURES = Path(__file__).parent.parent.parent / "fixtures" / "huawei"


class TestDisplayInterfaceBrief:
    """Tests for parsing 'display interface brief' command output."""

    @pytest.fixture
    def parser(self):
        return HuaweiParser()

    def test_parse_normal_output(self, parser):
        output = (FIXTURES / "display_interface_brief.txt").read_text()
        result = parser.parse_interface_brief(output)

        assert len(result) > 0
        assert all(hasattr(r, "name") for r in result)
        assert all(hasattr(r, "oper_status") for r in result)
        assert all(r.oper_status in ("up", "down") for r in result)

    def test_parse_empty_output(self, parser):
        output = (FIXTURES / "display_interface_brief_empty.txt").read_text()
        result = parser.parse_interface_brief(output)
        assert result == []

    def test_parse_single_interface(self, parser):
        output = (FIXTURES / "display_interface_brief_single.txt").read_text()
        result = parser.parse_interface_brief(output)
        assert len(result) == 1

    def test_interface_fields(self, parser):
        output = (FIXTURES / "display_interface_brief.txt").read_text()
        result = parser.parse_interface_brief(output)

        iface = result[0]
        assert isinstance(iface.name, str)
        assert iface.name != ""
        assert iface.oper_status in ("up", "down")


class TestDisplayOSPFPeerBrief:
    """Tests for parsing 'display ospf peer brief' command output."""

    @pytest.fixture
    def parser(self):
        return HuaweiParser()

    def test_parse_neighbors(self, parser):
        output = (FIXTURES / "display_ospf_peer_brief.txt").read_text()
        result = parser.parse_ospf_neighbors(output)

        assert len(result) > 0
        for neighbor in result:
            assert neighbor.neighbor_router_id != ""
            assert neighbor.state != ""
            assert neighbor.interface != ""

    def test_parse_empty_neighbors(self, parser):
        output = (FIXTURES / "display_ospf_peer_brief_empty.txt").read_text()
        result = parser.parse_ospf_neighbors(output)
        assert result == []


class TestDisplayBGPPeer:
    """Tests for parsing 'display bgp peer' command output."""

    @pytest.fixture
    def parser(self):
        return HuaweiParser()

    def test_parse_peers(self, parser):
        output = (FIXTURES / "display_bgp_peer.txt").read_text()
        result = parser.parse_bgp_peers(output)

        assert len(result) > 0
        for peer in result:
            assert peer.peer_address != ""
            assert peer.remote_as > 0
            assert peer.state != ""
```

### Datacom Parser Test Example

```python
# tests/unit/test_parsers/test_datacom_parsers.py

import pytest
from pathlib import Path
from src.drivers.datacom.parsers import DatacomParser

FIXTURES = Path(__file__).parent.parent.parent / "fixtures" / "datacom"


class TestShowInterfaceLink:
    """Tests for parsing 'show interface link' command output."""

    @pytest.fixture
    def parser(self):
        return DatacomParser()

    def test_parse_normal_output(self, parser):
        output = (FIXTURES / "show_interface_link.txt").read_text()
        result = parser.parse_interface_link(output)

        assert len(result) > 0
        for iface in result:
            assert iface.name != ""
            assert iface.oper_status in ("up", "down")

    def test_parse_empty_output(self, parser):
        output = (FIXTURES / "show_interface_link_empty.txt").read_text()
        result = parser.parse_interface_link(output)
        assert result == []


class TestShowLinkAggregationBrief:
    """Tests for parsing 'show link-aggregation brief' command output."""

    @pytest.fixture
    def parser(self):
        return DatacomParser()

    def test_parse_lags(self, parser):
        output = (FIXTURES / "show_link_aggregation_brief.txt").read_text()
        result = parser.parse_lag_brief(output)

        assert len(result) > 0
        for lag in result:
            assert lag.lag_id != ""
            assert lag.mode in ("static", "lacp")


class TestShowMPLSLDPNeighborBrief:
    """Tests for parsing 'show mpls ldp neighbor brief' command output."""

    @pytest.fixture
    def parser(self):
        return DatacomParser()

    def test_parse_ldp_neighbors(self, parser):
        output = (FIXTURES / "show_mpls_ldp_neighbor_brief.txt").read_text()
        result = parser.parse_ldp_neighbors(output)

        assert len(result) > 0
        for session in result:
            assert session.peer_address != ""
            assert session.state != ""
```

---

## 5. TTP Template Development Process

### Step 1: Examine the CLI Output

Look at the fixture file and identify the pattern:

**Tabular output:**
```
Interface        Status  Protocol
GE0/0/1          up      up
GE0/0/2          down    down
```

**Key-value output:**
```
Hostname: CORE-ROUTER-01
Model: S5700-52P-LI-AC
Version: V200R011C10SPC600
```

**Sectioned output:**
```
interface GigabitEthernet0/0/1
 description CORE-LINK
 ip address 10.0.0.1 255.255.255.252
```

### Step 2: Create TTP Template

**For tabular:**
```
<group name="interfaces">
{{ name | re("\\S+") | resub("^\\s+","") }} {{ oper_status }} {{ protocol_status }}
</group>
```

**For key-value:**
```
<group name="device">
Hostname: {{ hostname }}
Model: {{ model }}
Version: {{ version }}
</group>
```

**For sectioned:**
```
<group name="interfaces">
interface {{ name }}
 <group name="config">
 description {{ description | ORPHRASE }}
 ip address {{ ip_address }} {{ subnet_mask }}
 </group>
</group>
```

### Step 3: Run and Validate

```python
from ttp import ttp

def parse_with_template(output: str, template_path: str) -> list[dict]:
    template = Path(template_path).read_text()
    parser = ttp(data=output, template=template)
    parser.parse()
    results = parser.result()
    return results[0][0] if results and results[0] else []
```

---

## 6. Edge Case Fixtures

For every command, create these variations:

| Suffix | Description | Purpose |
|--------|-------------|---------|
| (none) | Normal output with multiple entries | Happy path |
| `_empty` | No entries (headers only, or empty response) | Empty handling |
| `_single` | Exactly one entry | Single item parsing |
| `_many` | Many entries (50+) | Performance and correctness |
| `_error` | Error response from device | Error detection |
| `_truncated` | Partially received output | Robustness |

---

## 7. Test Commands

```bash
# Run all parser tests
pytest tests/unit/test_parsers/ -v

# Run specific vendor parser tests
pytest tests/unit/test_parsers/test_huawei_parsers.py -v
pytest tests/unit/test_parsers/test_datacom_parsers.py -v

# Run with coverage
pytest tests/unit/test_parsers/ --cov=src/drivers --cov-report=term-missing

# Run specific test class
pytest tests/unit/test_parsers/test_huawei_parsers.py::TestDisplayInterfaceBrief -v
```

---

## 8. Parser Coverage Target

| Vendor | Commands | TTP Templates | Tests | Coverage |
|--------|----------|---------------|-------|----------|
| Huawei | ~30 | 30 | 90+ | 100% |
| Datacom | ~25 | 25 | 75+ | 100% |
| **Total** | **~55** | **55** | **165+** | **100%** |

Every TTP template must have at least 3 tests (normal, empty, single).
