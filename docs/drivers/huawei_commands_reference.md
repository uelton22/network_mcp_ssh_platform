# Huawei CLI Commands Reference
## Source: S1720, S2700, S5700, S6720 Series - V200R011C10 Command Reference

---

## CLI Behaviors & Prompts

| Item | Detail |
|------|--------|
| **User View prompt** | `<Huawei>` |
| **System View prompt** | `[Huawei]` |
| **Interface View prompt** | `[Huawei-GigabitEthernet0/0/1]` |
| **VLAN View prompt** | `[Huawei-vlan10]` |
| **OSPF View prompt** | `[Huawei-ospf-1]` |
| **BGP View prompt** | `[Huawei-bgp]` |
| **Enter System View** | `system-view` |
| **Return to User View** | `return` |
| **Go up one level** | `quit` |
| **Disable pager** | `screen-length 0 temporary` |
| **Set screen length** | `screen-length <lines>` (UI config view) |
| **Pagination** | Output uses `---- More ----` for paged display |
| **Save config** | `save` (User view) |
| **Display running config** | `display current-configuration` |
| **Display saved config** | `display saved-configuration` |
| **Display startup** | `display startup` |

---

## 1. System / Device Status Commands

### View: User View `<Huawei>` or System View `[Huawei]`

| Command | Description |
|---------|-------------|
| `display version` | Show software version, uptime, hardware info |
| `display current-configuration` | Show running configuration |
| `display current-configuration interface <if>` | Show interface config |
| `display saved-configuration` | Show saved configuration |
| `display startup` | Show next startup config and system files |
| `display device` | Show device status (slots, boards) |
| `display device manufacture-info` | Show manufacture date, serial number |
| `display esn` | Show Electronic Serial Number |
| `display elabel` | Show electronic labels |
| `display cpu-usage` | Show CPU usage |
| `display cpu-usage history` | Show CPU usage history |
| `display memory-usage` | Show memory usage |
| `display memory-usage threshold` | Show memory alarm thresholds |
| `display fan` | Show fan status |
| `display power` | Show power supply status |
| `display temperature` | Show temperature readings |
| `display transceiver` | Show optical transceiver info |
| `display transceiver diagnosis interface <if>` | Show transceiver diagnostics |
| `display clock` | Show system clock |
| `display calendar` | Show hardware clock |
| `display diagnostic-information` | Collect all diagnostic info |
| `display module-information` | Show installed modules |
| `display logbuffer` | Show log buffer |
| `display trapbuffer` | Show trap buffer |
| `display alarm active` | Show active alarms |
| `display alarm history` | Show alarm history |
| `display reboot-info` | Show last reboot info |
| `display patch-information` | Show patch info |
| `display license` | Show license info |
| `display license information` | Show license details |
| `display this` | Show current view config |
| `display history-command` | Show command history |
| `display users` | Show logged-in users |
| `display user-interface` | Show user interface status |
| `display copyright` | Show copyright info |
| `display compatible-information` | Show compatibility info |

### Configuration Mode Commands

| Command | View | Description |
|---------|------|-------------|
| `system-view` | User View | Enter system view |
| `quit` | Any | Exit current view |
| `return` | Any | Return to user view |
| `save` | User View | Save configuration |
| `sysname <name>` | System View | Set hostname |
| `clock datetime <HH:MM:SS> <YYYY-MM-DD>` | User View | Set date/time |
| `clock timezone <name> add/minus <offset>` | System View | Set timezone |
| `reboot` | User View | Reboot the device |
| `schedule reboot at <HH:MM> <YYYY-MM-DD>` | User View | Schedule reboot |
| `screen-length 0 temporary` | User View | Disable pager (temporary) |
| `screen-length <lines>` | User Interface View | Set screen length |
| `user-interface vty 0 4` | System View | Enter VTY config |
| `idle-timeout <min> [<sec>]` | User Interface View | Set idle timeout |
| `header login/shell information <text>` | System View | Set login banner |
| `super password` | System View | Set enable password |
| `compare configuration` | User View | Compare running vs saved config |
| `reset saved-configuration` | User View | Clear saved configuration |
| `configuration copy file to running` | User View | Load config from file |

---

## 2. Interface Commands

### View: User View or System View

| Command | Description |
|---------|-------------|
| `display interface` | Show all interface details |
| `display interface <type> <num>` | Show specific interface detail |
| `display interface brief` | Show brief interface summary |
| `display interface ethernet brief` | Show Ethernet interfaces brief |
| `display interface description` | Show interface descriptions |
| `display interface vlanif` | Show VLANIF interfaces |
| `display interface loopback` | Show loopback interfaces |
| `display interface null` | Show Null interface |
| `display interface eth-trunk` | Show Eth-Trunk interfaces |
| `display ip interface` | Show IP interface info |
| `display ip interface brief` | Show IP interface brief |
| `display ip interface description` | Show IP interface descriptions |
| `display counters interface <if>` | Show interface counters |
| `display counters rate` | Show interface counter rates |
| `display counters error` | Show interface error counters |
| `display counters top interface` | Show top interfaces by traffic |
| `display this interface <if>` | Show interface configuration |

### Interface Configuration

| Command | View | Description |
|---------|------|-------------|
| `interface <type> <num>` | System View | Enter interface config |
| `interface GigabitEthernet 0/0/1` | System View | Enter GE interface |
| `interface 10GE 0/0/1` | System View | Enter 10GE interface |
| `interface 40GE 0/0/1` | System View | Enter 40GE interface |
| `interface Vlanif <id>` | System View | Enter VLANIF interface |
| `interface LoopBack <num>` | System View | Enter Loopback interface |
| `interface Eth-Trunk <num>` | System View | Enter Eth-Trunk interface |
| `interface Tunnel <num>` | System View | Enter Tunnel interface |
| `ip address <ip> <mask>` | Interface View | Set IP address |
| `ip address <ip> <mask> sub` | Interface View | Set secondary IP |
| `description <text>` | Interface View | Set description |
| `shutdown` | Interface View | Admin down |
| `undo shutdown` | Interface View | Admin up |
| `speed { 10 \| 100 \| 1000 \| auto }` | Interface View | Set speed |
| `duplex { full \| half \| auto }` | Interface View | Set duplex |
| `negotiation auto` | Interface View | Enable auto-negotiation |
| `mtu <value>` | Interface View | Set MTU |
| `bandwidth <value>` | Interface View | Set bandwidth reference |
| `loopback { internal \| external }` | Interface View | Set loopback test |
| `restart` | Interface View | Restart interface |
| `portswitch` | Interface View | Switch to L2 mode |
| `undo portswitch` | Interface View | Switch to L3 mode |
| `statistic enable` | Interface View | Enable statistics |
| `reset counters interface <if>` | User View | Clear interface counters |

---

## 3. VLAN Commands

### View: System View / Interface View

| Command | Description |
|---------|-------------|
| `display vlan` | Show all VLANs |
| `display vlan <id>` | Show specific VLAN detail |
| `display vlan <id> verbose` | Show VLAN verbose info |
| `display port vlan` | Show port VLAN assignments |
| `display interface vlanif` | Show all VLANIF interfaces |

### VLAN Configuration

| Command | View | Description |
|---------|------|-------------|
| `vlan <id>` | System View | Create/enter VLAN |
| `vlan batch <id1> <id2> ...` | System View | Create multiple VLANs |
| `vlan range <start> <end>` | System View | Create VLAN range |
| `name <text>` | VLAN View | Set VLAN name |
| `description <text>` | VLAN View | Set VLAN description |
| `port default vlan <id>` | Interface View | Set access VLAN |
| `port link-type { access \| trunk \| hybrid }` | Interface View | Set port type |
| `port trunk allow-pass vlan { <id> \| all }` | Interface View | Allow VLANs on trunk |
| `port trunk pvid vlan <id>` | Interface View | Set trunk native VLAN |
| `port hybrid tagged vlan <id-list>` | Interface View | Set hybrid tagged VLANs |
| `port hybrid untagged vlan <id-list>` | Interface View | Set hybrid untagged VLANs |
| `port hybrid pvid vlan <id>` | Interface View | Set hybrid native VLAN |
| `interface vlanif <id>` | System View | Create/enter VLANIF |

---

## 4. Eth-Trunk / Link Aggregation (LAG) Commands

### View: User View / System View

| Command | Description |
|---------|-------------|
| `display eth-trunk` | Show all Eth-Trunks |
| `display eth-trunk <num>` | Show specific Eth-Trunk |
| `display interface eth-trunk <num>` | Show Eth-Trunk interface detail |
| `display eth-trunk load-balance` | Show load-balance config |
| `display lacp brief` | Show LACP brief |
| `display lacp statistics eth-trunk <num>` | Show LACP statistics |
| `display trunkmembership eth-trunk <num>` | Show trunk membership |
| `display trunk configuration` | Show trunk config |
| `display e-trunk` | Show E-Trunk info |

### Eth-Trunk Configuration

| Command | View | Description |
|---------|------|-------------|
| `interface Eth-Trunk <num>` | System View | Create/enter Eth-Trunk |
| `trunkport <type> <num>` | Eth-Trunk View | Add member port |
| `mode { manual load-balance \| lacp-static \| lacp }` | Eth-Trunk View | Set trunk mode |
| `load-balance { src-mac \| dst-mac \| src-dst-mac \| src-ip \| dst-ip \| src-dst-ip }` | Eth-Trunk View | Set load-balance mode |
| `max active-linknumber <num>` | Eth-Trunk View | Set max active links |
| `least active-linknumber <num>` | Eth-Trunk View | Set minimum active links |
| `lacp priority <value>` | Interface View | Set LACP port priority |
| `lacp system-priority <value>` | System View | Set LACP system priority |
| `lacp timeout { fast \| slow }` | Interface View | Set LACP timeout |
| `lacp preempt enable` | Eth-Trunk View | Enable LACP preempt |

---

## 5. OSPF Commands

### View: User View / System View

| Command | Description |
|---------|-------------|
| `display ospf peer` | Show OSPF neighbors |
| `display ospf peer brief` | Show OSPF neighbors brief |
| `display ospf routing` | Show OSPF routing table |
| `display ospf brief` | Show OSPF overview |
| `display ospf interface` | Show OSPF interfaces |
| `display ospf lsdb` | Show OSPF LSDB |
| `display ospf error` | Show OSPF errors |
| `display ospf abr-asbr` | Show OSPF ABR/ASBR info |
| `display ospf nexthop` | Show OSPF next-hops |
| `display ospf spf-statistics` | Show SPF computation stats |
| `display ospf cumulative` | Show OSPF cumulative stats |
| `display ospf vlink` | Show OSPF virtual links |
| `display ospf graceful-restart` | Show GR status |
| `display ospf bfd session` | Show OSPF BFD sessions |
| `display ospf global-statistics` | Show OSPF global stats |

### OSPF Configuration

| Command | View | Description |
|---------|------|-------------|
| `ospf <process-id> [router-id <id>]` | System View | Enter OSPF process |
| `area <area-id>` | OSPF View | Enter OSPF area |
| `network <ip> <wildcard>` | OSPF Area View | Advertise network |
| `ospf enable <process-id> area <area-id>` | Interface View | Enable OSPF on interface |
| `ospf cost <value>` | Interface View | Set OSPF cost |
| `ospf dr-priority <value>` | Interface View | Set DR priority |
| `ospf timer hello <sec>` | Interface View | Set Hello interval |
| `ospf timer dead <sec>` | Interface View | Set Dead interval |
| `ospf network-type { broadcast \| p2p \| p2mp \| nbma }` | Interface View | Set network type |
| `ospf authentication-mode { simple \| md5 \| hmac-sha256 }` | Interface View | Set auth mode |
| `default-route-advertise` | OSPF View | Originate default route |
| `import-route { static \| direct \| bgp \| rip \| isis }` | OSPF View | Redistribute routes |
| `filter-policy import` | OSPF View | Filter imported routes |
| `stub` | OSPF Area View | Set area as stub |
| `nssa` | OSPF Area View | Set area as NSSA |
| `vlink-peer <router-id>` | OSPF Area View | Create virtual link |
| `graceful-restart` | OSPF View | Enable graceful restart |
| `silent-interface <if>` | OSPF View | Suppress OSPF on interface |
| `bandwidth-reference <value>` | OSPF View | Set bandwidth reference |
| `reset ospf process` | User View | Reset OSPF process |
| `reset ospf counters` | User View | Reset OSPF counters |

---

## 6. BGP Commands

### View: User View / System View

| Command | Description |
|---------|-------------|
| `display bgp peer` | Show BGP peers |
| `display bgp peer verbose` | Show BGP peers detail |
| `display bgp routing-table` | Show BGP routing table |
| `display bgp routing-table <prefix>` | Show BGP route detail |
| `display bgp routing-table statistics` | Show BGP route statistics |
| `display bgp routing-table dampened` | Show dampened routes |
| `display bgp routing-table flap-info` | Show flap info |
| `display bgp routing-table label` | Show label routes |
| `display bgp routing-table peer <ip> advertised-routes` | Show advertised routes |
| `display bgp routing-table peer <ip> received-routes` | Show received routes |
| `display bgp group` | Show BGP groups |
| `display bgp network` | Show BGP network statements |
| `display bgp paths` | Show BGP path info |
| `display bgp error` | Show BGP errors |
| `display bgp vpnv4 routing-table` | Show VPNv4 routes |
| `display bgp vpnv4 brief` | Show VPNv4 brief |
| `display bgp vpnv6 routing-table` | Show VPNv6 routes |
| `display bgp ipv6 routing-table` | Show BGP IPv6 routes |
| `display bgp multicast routing-table` | Show BGP multicast routes |
| `display bgp bfd session` | Show BGP BFD sessions |
| `display bgp resource` | Show BGP resource usage |
| `display bgp update-peer-group` | Show BGP update groups |

### BGP Configuration

| Command | View | Description |
|---------|------|-------------|
| `bgp <as-number>` | System View | Enter BGP config |
| `router-id <ip>` | BGP View | Set router ID |
| `peer <ip> as-number <as>` | BGP View | Configure peer |
| `peer <ip> connect-interface <if>` | BGP View | Set update source |
| `peer <ip> next-hop-local` | BGP View | Set next-hop-self |
| `peer <ip> enable` | BGP AF View | Activate peer |
| `peer <ip> route-policy <name> { import \| export }` | BGP AF View | Apply route policy |
| `peer <ip> filter-policy { <acl> } { import \| export }` | BGP AF View | Apply filter |
| `peer <ip> advertise-community` | BGP AF View | Send communities |
| `peer <ip> reflect-client` | BGP AF View | Set as RR client |
| `peer <ip> default-route-advertise` | BGP AF View | Send default route |
| `peer <ip> password` | BGP View | Set MD5 auth |
| `group <name> { internal \| external }` | BGP View | Create peer group |
| `network <prefix> <mask>` | BGP AF View | Originate network |
| `import-route { static \| direct \| ospf \| isis \| rip }` | BGP AF View | Redistribute routes |
| `ipv4-family unicast` | BGP View | Enter IPv4 unicast AF |
| `ipv4-family vpnv4` | BGP View | Enter VPNv4 AF |
| `ipv6-family unicast` | BGP View | Enter IPv6 AF |
| `default local-preference <value>` | BGP View | Set default LP |
| `default med <value>` | BGP View | Set default MED |
| `reflector cluster-id <id>` | BGP View | Set cluster ID |
| `confederation id <as>` | BGP View | Set confederation |
| `graceful-restart` | BGP View | Enable GR |
| `dampening` | BGP AF View | Enable dampening |
| `maximum load-balancing <num>` | BGP AF View | Set ECMP |
| `refresh bgp all { import \| export }` | User View | Soft reset BGP |
| `reset bgp all` | User View | Hard reset BGP |

---

## 7. IS-IS Commands

### View: User View / System View

| Command | Description |
|---------|-------------|
| `display isis peer` | Show IS-IS neighbors |
| `display isis brief` | Show IS-IS overview |
| `display isis interface` | Show IS-IS interfaces |
| `display isis route` | Show IS-IS routes |
| `display isis lsdb` | Show IS-IS LSDB |
| `display isis error` | Show IS-IS errors |
| `display isis statistics` | Show IS-IS statistics |
| `display isis spf-log` | Show IS-IS SPF log |
| `display isis name-table` | Show IS-IS name mapping |
| `display isis bfd session` | Show IS-IS BFD sessions |
| `display isis traffic-eng link` | Show IS-IS TE links |

### IS-IS Configuration

| Command | View | Description |
|---------|------|-------------|
| `isis <process-id>` | System View | Enter IS-IS process |
| `network-entity <NET>` | IS-IS View | Set NET address |
| `is-level { level-1 \| level-2 \| level-1-2 }` | IS-IS View | Set IS-IS level |
| `isis enable <process-id>` | Interface View | Enable IS-IS on interface |
| `isis cost <value>` | Interface View | Set IS-IS cost |
| `isis circuit-level` | Interface View | Set circuit level |
| `isis circuit-type` | Interface View | Set circuit type |
| `isis timer hello <sec>` | Interface View | Set hello interval |
| `isis dis-priority <value>` | Interface View | Set DIS priority |
| `import-route { static \| direct \| ospf \| bgp }` | IS-IS View | Redistribute routes |

---

## 8. IP Routing Table Commands

### View: User View

| Command | Description |
|---------|-------------|
| `display ip routing-table` | Show IPv4 routing table |
| `display ip routing-table <prefix> [<mask>]` | Show specific route |
| `display ip routing-table protocol <protocol>` | Show routes by protocol |
| `display ip routing-table statistics` | Show routing stats |
| `display ip routing-table verbose` | Show detailed routing table |
| `display ip routing-table limit` | Show route limits |
| `display fib` | Show FIB table |
| `display fib <prefix>` | Show specific FIB entry |
| `display fib statistics` | Show FIB statistics |
| `display ipv6 routing-table` | Show IPv6 routing table |
| `display ipv6 routing-table statistics` | Show IPv6 route stats |
| `display router id` | Show router ID |

### Static Route Configuration

| Command | View | Description |
|---------|------|-------------|
| `ip route-static <dest> <mask> <nexthop>` | System View | Add static route |
| `ip route-static <dest> <mask> <nexthop> preference <val>` | System View | Static route with preference |
| `ip route-static <dest> <mask> <interface>` | System View | Static route via interface |
| `ipv6 route-static <prefix>/<len> <nexthop>` | System View | IPv6 static route |

---

## 9. MPLS Commands

### View: User View / System View

| Command | Description |
|---------|-------------|
| `display mpls lsp` | Show MPLS LSPs |
| `display mpls lsp verbose` | Show LSP details |
| `display mpls lsp statistics` | Show LSP statistics |
| `display mpls ldp` | Show LDP overview |
| `display mpls ldp session` | Show LDP sessions |
| `display mpls ldp session verbose` | Show LDP session details |
| `display mpls ldp peer` | Show LDP peers |
| `display mpls ldp interface` | Show MPLS LDP interfaces |
| `display mpls ldp lsp` | Show LDP LSPs |
| `display mpls ldp adjacency` | Show LDP adjacencies |
| `display mpls ldp remote-peer` | Show remote LDP peers |
| `display mpls interface` | Show MPLS-enabled interfaces |
| `display mpls label-stack` | Show MPLS label stacks |
| `display mpls static-lsp` | Show static LSPs |
| `display mpls route-state` | Show MPLS route state |
| `display mpls bfd session` | Show MPLS BFD sessions |
| `display mpls graceful-restart` | Show MPLS GR status |
| `display mpls rsvp-te` | Show RSVP-TE info |
| `display mpls rsvp-te established` | Show established tunnels |
| `display mpls rsvp-te interface` | Show RSVP-TE interfaces |
| `display mpls rsvp-te peer` | Show RSVP-TE peers |
| `display mpls rsvp-te session` | Show RSVP-TE sessions |
| `display mpls rsvp-te statistics` | Show RSVP-TE statistics |
| `display mpls te tunnel-interface` | Show TE tunnel interfaces |
| `display mpls te tunnel` | Show TE tunnels |
| `display mpls te tunnel path` | Show TE tunnel paths |
| `display mpls te cspf destination` | Show CSPF calculations |
| `display mpls static-cr-lsp` | Show static CR-LSPs |
| `display mpls l2vc` | Show L2 VCs |
| `display mpls l2vc brief` | Show L2 VC brief |
| `display mpls l2vpn` | Show L2VPN info |
| `ping lsp <prefix> <mask>` | MPLS ping |
| `tracert lsp <prefix> <mask>` | MPLS traceroute |

### MPLS Configuration

| Command | View | Description |
|---------|------|-------------|
| `mpls lsr-id <ip>` | System View | Set MPLS LSR ID |
| `mpls` | System View | Enable MPLS globally |
| `mpls` | Interface View | Enable MPLS on interface |
| `mpls ldp` | System View | Enable LDP globally |
| `mpls ldp` | Interface View | Enable LDP on interface |
| `mpls ldp remote-peer <name>` | System View | Configure remote LDP peer |
| `mpls ldp transport-address <ip>` | MPLS-LDP View | Set LDP transport address |
| `mpls ldp timer keepalive-hold <sec>` | MPLS-LDP View | Set keepalive timer |
| `mpls ldp timer hello-hold <sec>` | MPLS-LDP View | Set hello hold timer |
| `static-lsp ingress <name> destination <ip> <mask> nexthop <ip> out-label <label>` | System View | Create ingress static LSP |
| `static-lsp transit <name> incoming-interface <if> in-label <label> nexthop <ip> out-label <label>` | System View | Create transit static LSP |
| `static-lsp egress <name> incoming-interface <if> in-label <label>` | System View | Create egress static LSP |
| `lsp-trigger { all \| ip-prefix <name> \| host \| none }` | MPLS-LDP View | Set LSP trigger |
| `graceful-restart` | MPLS-LDP View | Enable LDP GR |
| `ttl propagate { public \| vpn }` | MPLS View | Set TTL propagation |
| `mpls te` | Interface View | Enable MPLS TE on interface |
| `mpls rsvp-te` | Interface View | Enable RSVP-TE |
| `mpls te bandwidth <value>` | Interface View | Set TE bandwidth |

---

## 10. LDP Commands

### (Included within MPLS section above)

| Command | Description |
|---------|-------------|
| `display mpls ldp` | Show LDP configuration overview |
| `display mpls ldp session` | Show LDP sessions |
| `display mpls ldp session verbose` | Show LDP session details |
| `display mpls ldp session statistics` | Show session statistics |
| `display mpls ldp peer` | Show LDP peers |
| `display mpls ldp peer statistics` | Show peer statistics |
| `display mpls ldp interface` | Show LDP-enabled interfaces |
| `display mpls ldp lsp` | Show LDP-generated LSPs |
| `display mpls ldp lsp statistics` | Show LDP LSP stats |
| `display mpls ldp adjacency` | Show LDP adjacencies |
| `display mpls ldp adjacency statistics` | Show adjacency stats |
| `display mpls ldp remote-peer` | Show remote LDP peers |
| `display mpls ldp error packet` | Show LDP error packets |
| `display mpls ldp event adjacency-down` | Show adjacency-down events |
| `display mpls ldp event session-down` | Show session-down events |

---

## 11. VPN / VRF (BGP/MPLS IP VPN) Commands

### View: User View / System View

| Command | Description |
|---------|-------------|
| `display ip vpn-instance` | Show all VPN instances |
| `display ip vpn-instance <name>` | Show specific VPN instance |
| `display ip vpn-instance verbose` | Show VPN instance details |
| `display ip vpn-instance <name> interface` | Show VPN interfaces |
| `display ip vpn-instance import-vt` | Show import VPN targets |
| `display ip routing-table vpn-instance <name>` | Show VPN routing table |
| `display bgp vpnv4 routing-table` | Show VPNv4 BGP routes |
| `display bgp vpnv4 routing-table <rd>` | Show specific RD routes |
| `display bgp vpnv6 routing-table` | Show VPNv6 BGP routes |
| `display tunnel-info` | Show tunnel info |
| `display tunnel-policy` | Show tunnel policies |
| `display l3vpn vpn-list tunnel-policy` | Show L3VPN tunnel policies |
| `display ip prefix-limit statistics` | Show prefix limit stats |

### VPN Configuration

| Command | View | Description |
|---------|------|-------------|
| `ip vpn-instance <name>` | System View | Create VPN instance |
| `ipv4-family` | VPN Instance View | Enter VPN IPv4 AF |
| `ipv6-family` | VPN Instance View | Enter VPN IPv6 AF |
| `route-distinguisher <rd>` | VPN Instance View | Set RD |
| `vpn-target <rt> { export-extcommunity \| import-extcommunity \| both }` | VPN AF View | Set RT |
| `ip binding vpn-instance <name>` | Interface View | Bind interface to VPN |
| `tunnel-policy <name>` | System View | Create tunnel policy |
| `tunnel select-seq { cr-lsp \| ldp \| gre }` | Tunnel Policy View | Set tunnel selection |
| `apply-label per-instance` | BGP VPNv4 AF View | Per-VPN label allocation |
| `apply-label per-route` | BGP VPNv4 AF View | Per-route label allocation |

---

## 12. VPLS Commands

### View: User View / System View

| Command | Description |
|---------|-------------|
| `display vsi` | Show all VSIs |
| `display vsi <name>` | Show specific VSI |
| `display vsi verbose` | Show VSI details |
| `display vsi services` | Show VSI services |
| `display vsi statistics` | Show VSI statistics |
| `display vsi remote` | Show remote VSI peers |
| `display vsi mac-withdraw loop-detect` | Show MAC withdraw loop detect |
| `display vpls connection` | Show VPLS connections |
| `display vpls forwarding-info` | Show VPLS forwarding info |
| `display bgp vpls` | Show BGP VPLS |
| `display bgp l2vpn-ad routing-table` | Show L2VPN-AD routes |
| `display traffic-statistics vsi` | Show VSI traffic stats |
| `ping vpls <vsi-name> <mac> <ip>` | VPLS ping |
| `tracert vpls` | VPLS traceroute |

### VPLS Configuration

| Command | View | Description |
|---------|------|-------------|
| `vsi <name> static` | System View | Create static VSI |
| `vsi <name> auto` | System View | Create auto-discovery VSI |
| `pwsignal ldp` | VSI View | Set PW signaling to LDP |
| `pwsignal bgp` | VSI View | Set PW signaling to BGP |
| `peer <ip> pw-id <id>` | VSI-LDP View | Add LDP peer |
| `encapsulation { ethernet \| vlan }` | VSI View | Set encapsulation |
| `mtu <value>` | VSI View | Set MTU |
| `l2 binding vsi <name>` | SubInterface View | Bind to VSI |
| `mac-withdraw enable` | VSI View | Enable MAC withdraw |
| `tnl-policy <name>` | VSI View | Apply tunnel policy |
| `shutdown` / `undo shutdown` | VSI View | Admin VSI down/up |

---

## 13. VLL / VPWS Commands

### View: User View / System View

| Command | Description |
|---------|-------------|
| `display mpls l2vc` | Show L2 virtual circuits |
| `display mpls l2vc brief` | Show L2 VC brief |
| `display mpls l2vc interface <if>` | Show L2 VC for interface |
| `display mpls l2vpn` | Show L2VPN overview |
| `display mpls l2vpn vpws` | Show VPWS info |
| `display mpls l2vpn connection` | Show L2VPN connections |
| `display mpls l2vpn forwarding-info` | Show L2VPN forwarding |
| `display mpls static-l2vc` | Show static L2 VCs |
| `display mpls static-l2vc brief` | Show static L2 VC brief |
| `display mpls switch-l2vc` | Show multi-segment PWs |
| `display vll ccc` | Show VLL CCC info |
| `ping vc <if> <peer-ip> <pw-id>` | PW ping |
| `tracert vc <if> <peer-ip> <pw-id>` | PW traceroute |

### VLL/VPWS Configuration

| Command | View | Description |
|---------|------|-------------|
| `mpls l2vc <peer-ip> <pw-id>` | Interface View | Create dynamic PW (Martini) |
| `mpls l2vc <peer-ip> <pw-id> tunnel-policy <name>` | Interface View | PW with tunnel policy |
| `mpls static-l2vc destination <ip> transmit-label <lbl> receive-label <lbl>` | Interface View | Create static PW |
| `mpls l2vpn` | System View | Enable L2VPN |

---

## 14. LLDP Commands

### View: User View / System View

| Command | Description |
|---------|-------------|
| `display lldp local` | Show local LLDP info |
| `display lldp neighbor` | Show LLDP neighbors |
| `display lldp neighbor brief` | Show LLDP neighbors brief |
| `display lldp neighbor interface <if>` | Show neighbor on interface |
| `display lldp statistics` | Show LLDP statistics |
| `display lldp tlv-config` | Show LLDP TLV configuration |
| `display cdp neighbor` | Show CDP neighbors (compatibility) |
| `display cdp neighbor brief` | Show CDP neighbors brief |
| `display cdp local` | Show CDP local info |
| `display cdp statistics` | Show CDP statistics |

### LLDP Configuration

| Command | View | Description |
|---------|------|-------------|
| `lldp enable` | System View | Enable LLDP globally |
| `lldp enable` | Interface View | Enable LLDP on interface |
| `undo lldp enable` | Interface View | Disable LLDP on interface |
| `lldp management-address <ip>` | System View | Set LLDP management address |
| `lldp message-transmission interval <sec>` | System View | Set LLDP TX interval |
| `lldp message-transmission hold-multiplier <val>` | System View | Set LLDP hold multiplier |
| `lldp message-transmission delay <sec>` | System View | Set LLDP TX delay |
| `lldp restart-delay <sec>` | System View | Set LLDP restart delay |
| `lldp tlv-enable basic-tlv { all \| management-address \| port-description \| system-capability \| system-description \| system-name }` | Interface View | Enable basic TLVs |
| `lldp tlv-enable dot1-tlv { all \| port-vlan-id \| protocol-vlan-id \| vlan-name }` | Interface View | Enable 802.1 TLVs |
| `lldp tlv-enable dot3-tlv { all \| mac-physic \| max-frame-size \| power }` | Interface View | Enable 802.3 TLVs |
| `lldp compliance cdp receive` | Interface View | Enable CDP receive |
| `lldp compliance cdp txrx` | Interface View | Enable CDP TX/RX |
| `lldp trap-interval <sec>` | System View | Set trap interval |
| `lldp clear neighbor` | User View | Clear LLDP neighbor table |
| `reset lldp statistics` | User View | Clear LLDP statistics |

---

## 15. ARP Commands

### View: User View / System View

| Command | Description |
|---------|-------------|
| `display arp` | Show ARP table |
| `display arp all` | Show all ARP entries |
| `display arp interface <if>` | Show ARP for interface |
| `display arp dynamic` | Show dynamic ARP entries |
| `display arp static` | Show static ARP entries |
| `display arp statistics` | Show ARP statistics |
| `display arp vpn-instance <name>` | Show ARP for VPN instance |
| `display arp network <ip> <mask>` | Show ARP for network |
| `display arp packet statistics` | Show ARP packet stats |
| `display arp ip-conflict track` | Show ARP IP conflict info |

### ARP Configuration

| Command | View | Description |
|---------|------|-------------|
| `arp static <ip> <mac>` | System View | Add static ARP entry |
| `arp expire-time <min>` | System View | Set ARP aging time |
| `arp-proxy enable` | Interface View | Enable proxy ARP |
| `arp anti-attack rate-limit enable` | Interface View | Enable ARP rate limit |
| `arp anti-attack check user-bind enable` | System View | Enable DAI |
| `reset arp` | User View | Clear ARP table |
| `reset arp packet statistics` | User View | Clear ARP stats |

---

## 16. MAC Address Table Commands

### View: User View / System View

| Command | Description |
|---------|-------------|
| `display mac-address` | Show MAC address table |
| `display mac-address <mac>` | Show specific MAC |
| `display mac-address vlan <id>` | Show MAC for VLAN |
| `display mac-address interface <if>` | Show MAC for interface |
| `display mac-address dynamic` | Show dynamic MACs |
| `display mac-address static` | Show static MACs |
| `display mac-address blackhole` | Show blackhole MACs |
| `display mac-address aging-time` | Show MAC aging time |
| `display mac-address summary` | Show MAC table summary |
| `display mac-address total-number` | Show total MAC count |
| `display mac-address flapping` | Show MAC flapping info |
| `display mac-address flapping record` | Show flapping records |
| `display mac-limit` | Show MAC limit config |

### MAC Configuration

| Command | View | Description |
|---------|------|-------------|
| `mac-address static <mac> <if> vlan <id>` | System View | Add static MAC |
| `mac-address blackhole <mac> vlan <id>` | System View | Add blackhole MAC |
| `mac-address aging-time <sec>` | System View | Set MAC aging time |
| `mac-address flapping detection` | System View | Enable flapping detection |
| `mac-limit maximum <num>` | Interface View | Set MAC limit |
| `undo mac-address` | System View | Delete MAC entries |

---

## 17. STP / RSTP / MSTP Commands

### View: User View / System View

| Command | Description |
|---------|-------------|
| `display stp` | Show STP status |
| `display stp brief` | Show STP brief |
| `display stp interface <if>` | Show STP interface detail |
| `display stp active` | Show active STP instances |
| `display stp bridge` | Show STP bridge info |
| `display stp global` | Show STP global config |
| `display stp region-configuration` | Show MSTP region config |
| `display stp topology-change` | Show TC info |
| `display stp vlan <id>` | Show VBST VLAN info |

### STP Configuration

| Command | View | Description |
|---------|------|-------------|
| `stp enable` | System View | Enable STP globally |
| `stp mode { stp \| rstp \| mstp }` | System View | Set STP mode |
| `stp priority <value>` | System View | Set bridge priority |
| `stp root primary` | System View | Set as root bridge |
| `stp root secondary` | System View | Set as secondary root |
| `stp edged-port default` | System View | Set all ports as edge |
| `stp bpdu-protection` | System View | Enable BPDU protection |
| `stp edged-port enable` | Interface View | Set port as edge |
| `stp port priority <value>` | Interface View | Set port priority |
| `stp cost <value>` | Interface View | Set port cost |
| `stp bpdu-filter enable` | Interface View | Enable BPDU filter |
| `stp root-protection` | Interface View | Enable root protection |
| `stp loop-protection` | Interface View | Enable loop protection |
| `stp region-configuration` | System View | Enter MSTP region |
| `region-name <name>` | MSTP Region View | Set region name |
| `instance <id> vlan <vlan-list>` | MSTP Region View | Map VLANs to instance |
| `revision-level <num>` | MSTP Region View | Set revision level |
| `active region-configuration` | MSTP Region View | Activate region config |

---

## 18. BFD Commands

### View: User View / System View

| Command | Description |
|---------|-------------|
| `display bfd session` | Show BFD sessions |
| `display bfd session all` | Show all BFD sessions |
| `display bfd configuration` | Show BFD config |
| `display bfd interface` | Show BFD interfaces |
| `display bfd statistics` | Show BFD statistics |

---

## 19. VRRP Commands

### View: User View / System View

| Command | Description |
|---------|-------------|
| `display vrrp` | Show VRRP status |
| `display vrrp brief` | Show VRRP brief |
| `display vrrp interface <if>` | Show VRRP on interface |
| `display vrrp statistics` | Show VRRP statistics |

### VRRP Configuration

| Command | View | Description |
|---------|------|-------------|
| `vrrp vrid <id> virtual-ip <ip>` | Interface View | Create VRRP group |
| `vrrp vrid <id> priority <value>` | Interface View | Set VRRP priority |
| `vrrp vrid <id> preempt-mode timer delay <sec>` | Interface View | Set preempt delay |
| `vrrp vrid <id> timer advertise <sec>` | Interface View | Set advertise timer |
| `vrrp vrid <id> track interface <if> reduced <val>` | Interface View | Track interface |
| `vrrp vrid <id> authentication-mode` | Interface View | Set authentication |

---

## 20. DHCP Commands

### View: User View / System View

| Command | Description |
|---------|-------------|
| `display dhcp server statistics` | Show DHCP server stats |
| `display dhcp client` | Show DHCP client info |
| `display dhcp relay` | Show DHCP relay config |
| `display dhcp relay statistics` | Show DHCP relay stats |
| `display ip pool` | Show DHCP pools |
| `display ip pool <name>` | Show specific pool |
| `display dhcp snooping` | Show DHCP snooping info |
| `display dhcp snooping user-bind` | Show snooping bindings |
| `display dhcp snooping configuration` | Show snooping config |

---

## 21. ACL Commands

### View: System View

| Command | Description |
|---------|-------------|
| `display acl` | Show all ACLs |
| `display acl <number>` | Show specific ACL |
| `display acl resource` | Show ACL resource usage |
| `display time-range` | Show time ranges |

### ACL Configuration

| Command | View | Description |
|---------|------|-------------|
| `acl <number>` | System View | Create/enter ACL (2000-2999 basic, 3000-3999 advanced) |
| `acl name <name> { basic \| advanced \| link \| user }` | System View | Create named ACL |
| `rule <id> { permit \| deny } source <ip> <wildcard>` | Basic ACL View | Basic ACL rule |
| `rule <id> { permit \| deny } { ip \| tcp \| udp } source <ip> <wildcard> destination <ip> <wildcard>` | Advanced ACL View | Advanced ACL rule |

---

## 22. NTP Commands

### View: User View / System View

| Command | Description |
|---------|-------------|
| `display ntp-service status` | Show NTP status |
| `display ntp-service sessions` | Show NTP sessions |
| `display ntp-service trace` | Show NTP trace |
| `display ntp-service statistics packet` | Show NTP packet stats |

### NTP Configuration

| Command | View | Description |
|---------|------|-------------|
| `ntp-service unicast-server <ip>` | System View | Add NTP server |
| `ntp-service source-interface <if>` | System View | Set NTP source |
| `ntp-service authentication enable` | System View | Enable NTP auth |
| `ntp-service refclock-master <stratum>` | System View | Set as NTP master |

---

## 23. SNMP Commands

### View: System View

| Command | Description |
|---------|-------------|
| `display snmp-agent` | Show SNMP agent config |
| `display snmp-agent community` | Show SNMP communities |
| `display snmp-agent group` | Show SNMP groups |
| `display snmp-agent usm-user` | Show SNMP users |
| `display snmp-agent target-host` | Show SNMP targets |
| `display snmp-agent statistics` | Show SNMP statistics |
| `display snmp-agent sys-info` | Show SNMP system info |
| `display snmp-agent mib-view` | Show MIB views |

---

## 24. QoS Commands

### View: System View / Interface View

| Command | Description |
|---------|-------------|
| `display traffic policy` | Show traffic policies |
| `display traffic policy statistics` | Show policy statistics |
| `display traffic classifier` | Show classifiers |
| `display traffic behavior` | Show behaviors |
| `display qos configuration` | Show QoS config |
| `display qos car` | Show QoS CAR |
| `display qos lr` | Show QoS line rate |
| `display qos queue statistics` | Show queue statistics |
| `display diffserv domain` | Show DiffServ domains |

---

## 25. Network Diagnostic Commands

### View: User View

| Command | Description |
|---------|-------------|
| `ping <ip>` | ICMP ping |
| `ping -c <count> -t <timeout> <ip>` | Ping with options |
| `ping -a <source-ip> <ip>` | Ping from source |
| `ping -vpn-instance <name> <ip>` | Ping in VRF |
| `tracert <ip>` | Traceroute |
| `tracert -a <source-ip> <ip>` | Traceroute from source |
| `tracert -vpn-instance <name> <ip>` | Traceroute in VRF |
| `ping lsp <prefix> <mask>` | MPLS LSP ping |
| `tracert lsp <prefix> <mask>` | MPLS LSP traceroute |
| `ping vc <if> <peer-ip> <pw-id>` | PW ping |
| `tracert vc <if> <peer-ip> <pw-id>` | PW traceroute |
| `ping vpls <vsi-name> <mac> <ip>` | VPLS ping |
| `display nqa results` | Show NQA results |
| `display nqa history` | Show NQA history |

---

## 26. File & System Management Commands

### View: User View

| Command | Description |
|---------|-------------|
| `dir` | List files |
| `dir <path>` | List files in path |
| `more <filename>` | View file contents |
| `copy <src> <dst>` | Copy file |
| `delete <filename>` | Delete file |
| `rename <old> <new>` | Rename file |
| `save` | Save configuration |
| `startup system-software <file>` | Set next startup system software |
| `startup saved-configuration <file>` | Set next startup config |
| `startup patch <file>` | Set next startup patch |
| `reset saved-configuration` | Clear saved config |
| `display startup` | Show startup files |
| `reboot` | Reboot device |
| `compare configuration` | Compare running vs saved |
| `display changed-configuration time` | Show last config change time |

---

## 27. Mirroring Commands

### View: System View

| Command | Description |
|---------|-------------|
| `display observe-port` | Show observe ports |
| `display port-mirroring` | Show port mirroring config |

### Mirroring Configuration

| Command | View | Description |
|---------|------|-------------|
| `observe-port <id> interface <if>` | System View | Set observe port |
| `port-mirroring to observe-port <id> { inbound \| outbound \| both }` | Interface View | Set port mirroring |

---

## 28. Routing Policy Commands

### View: System View

| Command | Description |
|---------|-------------|
| `display route-policy` | Show route policies |
| `display ip ip-prefix` | Show IP prefix lists |
| `display ip community-filter` | Show community filters |
| `display ip as-path-filter` | Show AS path filters |

### Route Policy Configuration

| Command | View | Description |
|---------|------|-------------|
| `route-policy <name> { permit \| deny } node <seq>` | System View | Create route policy |
| `if-match ip-prefix <name>` | Route Policy View | Match IP prefix |
| `if-match as-path-filter <num>` | Route Policy View | Match AS path |
| `if-match community-filter <name>` | Route Policy View | Match community |
| `apply local-preference <value>` | Route Policy View | Set local preference |
| `apply community <value>` | Route Policy View | Set community |
| `apply cost <value>` | Route Policy View | Set cost/metric |
| `ip ip-prefix <name> { permit \| deny } <prefix> <len> [greater-equal <ge> less-equal <le>]` | System View | Create prefix list |
| `ip as-path-filter <num> { permit \| deny } <regex>` | System View | Create AS path filter |

---

## Summary of Key "display" Commands for Automation

```
# Device Info
display version
display current-configuration
display device
display esn
display cpu-usage
display memory-usage

# Interfaces
display interface brief
display interface <type> <num>
display ip interface brief
display counters interface

# L2 Switching
display vlan
display mac-address
display mac-address vlan <id>
display eth-trunk
display lacp brief
display stp brief

# Routing
display ip routing-table
display ip routing-table protocol <proto>
display ip routing-table vpn-instance <name>
display ospf peer
display ospf routing
display ospf interface
display ospf lsdb
display bgp peer
display bgp routing-table
display bgp vpnv4 routing-table
display isis peer
display isis route

# MPLS
display mpls lsp
display mpls ldp session
display mpls ldp peer
display mpls ldp interface
display mpls interface
display mpls static-lsp
display mpls rsvp-te
display mpls te tunnel-interface

# VPN
display ip vpn-instance
display ip vpn-instance verbose

# VPLS
display vsi
display vpls connection

# VPWS/VLL
display mpls l2vc
display mpls l2vc brief

# LLDP
display lldp neighbor
display lldp neighbor brief
display lldp local
display lldp statistics

# ARP
display arp
display arp interface <if>

# BFD/VRRP
display bfd session all
display vrrp

# NTP
display ntp-service status
display ntp-service sessions

# SNMP
display snmp-agent
display snmp-agent community

# QoS
display traffic policy statistics
display qos queue statistics

# Diagnostics
ping <ip>
tracert <ip>
ping lsp <prefix> <mask>
```
