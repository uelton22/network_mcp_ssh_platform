from __future__ import annotations

HUAWEI_CAPABILITIES: dict[str, bool] = {
    "interfaces": True,
    "vlans": True,
    "mac_table": True,
    "arp_table": True,
    "lag": True,
    "ospf": True,
    "bgp": True,
    "isis": True,
    "mpls": True,
    "ldp": True,
    "rsvp_te": True,
    "vpls": True,
    "vpws": True,
    "l3vpn": True,
    "lldp": True,
    "bfd": True,
    "vrrp": True,
    "stp": True,
    "config_commit": False,
    "json_output": False,
}
