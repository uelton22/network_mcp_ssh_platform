from __future__ import annotations

DATACOM_COMMANDS: dict[str, str] = {
    # Device
    "device_info": "show platform",
    "device_hostname": "show running-config hostname",
    "device_uptime": "uptime",
    "running_config": "show running-config",
    "running_config_section": "show running-config {section}",
    "cpu_usage": "show system cpu",
    "memory_usage": "show system memory",
    "environment": "show environment",
    "inventory": "show inventory",
    "alarms": "show alarm",

    # Interfaces
    "interfaces_brief": "show interface link",
    "interface_detail": "show interface {type} {id}",
    "interface_counters": "show interface {type} {id} statistics",
    "interface_utilization": "show interface utilization",

    # L2
    "vlan_config": "show running-config dot1q",
    "mac_table": "show mac-address-table",
    "mac_table_vlan": "show mac-address-table vlan {vlan}",

    # LAG
    "lag_summary": "show link-aggregation brief",
    "lag_members": "show link-aggregation interfaces",
    "lacp_brief": "show link-aggregation lacp brief",

    # Routing Protocols
    "ospf_neighbors": "show ip ospf neighbor brief",
    "bgp_summary": "show ip bgp summary",
    "bgp_peers": "show ip bgp neighbor brief",
    "bgp_routes": "show ip bgp route",
    "routing_table": "show ip route",
    "routing_table_vrf": "show ip route vrf {vrf}",

    # MPLS
    "mpls_ldp_neighbors": "show mpls ldp neighbor brief",
    # L2VPN
    "vpn_instances": "show ip interface vrf all brief",
    "vpls_brief": "show mpls l2vpn vpls-group brief",
    "vpws_brief": "show mpls l2vpn vpws-group brief",

    # LLDP
    "lldp_neighbors": "show lldp neighbor brief",

    # ARP / Host
    "arp_table": "show ip host-table brief",
    "arp_table_vrf": "show ip host-table vrf {vrf} brief",

    # Diagnostics
    "ping": "ping {destination} count {count}",
    "traceroute": "traceroute {destination}",
}
