from __future__ import annotations

HUAWEI_COMMANDS: dict[str, str] = {
    # Device Info
    "device_info": "display version",
    "device_hostname": "display current-configuration | include sysname",
    "running_config": "display current-configuration",
    "running_config_section": "display current-configuration interface {section}",
    "device_status": "display device",
    "serial_number": "display esn",
    "cpu_usage": "display cpu-usage",
    "memory_usage": "display memory-usage",
    "environment": "display environment",
    "fans": "display fan",
    "power_supplies": "display power",
    "alarms": "display alarm active",
    "inventory": "display elabel",

    # Interfaces
    "interfaces_brief": "display interface brief",
    "interface_detail": "display interface {interface}",
    "ip_interfaces": "display ip interface brief",
    "interface_counters": "display counters interface {interface}",
    "interface_errors": "display counters error",
    "interface_description": "display interface description",

    # L2 Switching
    "vlan_table": "display vlan",
    "mac_table": "display mac-address",
    "mac_table_vlan": "display mac-address vlan {vlan}",

    # LAG / Eth-Trunk
    "lag_summary": "display eth-trunk",
    "lag_detail": "display eth-trunk {trunk_id}",
    "lacp_statistics": "display lacp statistics eth-trunk {trunk_id}",

    # OSPF
    "ospf_neighbors": "display ospf peer brief",
    "ospf_neighbors_detail": "display ospf peer",

    # BGP
    "bgp_peers": "display bgp peer",
    "bgp_routes": "display bgp routing-table",

    # IP Routing
    "routing_table": "display ip routing-table",
    "routing_table_vrf": "display ip routing-table vpn-instance {vrf}",

    # MPLS
    "mpls_ldp_session": "display mpls ldp session",

    # VPN
    "vpn_instances": "display ip vpn-instance",
    "vpn_instance_detail": "display ip vpn-instance verbose",

    # VPLS
    "vpls_vsi": "display vsi",
    "vpls_vsi_detail": "display vsi verbose",

    # VPWS / VLL
    "vpws_l2vc": "display mpls l2vc",
    "vpws_l2vc_brief": "display mpls l2vc brief",

    # LLDP
    "lldp_neighbors": "display lldp neighbor brief",

    # ARP
    "arp_table": "display arp",
    "arp_table_vrf": "display arp vpn-instance {vrf}",

    # Diagnostics
    "ping": "ping -c {count} {destination}",
    "traceroute": "tracert {destination}",
}
