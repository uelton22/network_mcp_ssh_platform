# Datacom DmOS 12.0.0 - CLI Commands Reference (Extracted)
## Para Plataforma de Automação de Rede

---

## INFORMAÇÕES GERAIS DO CLI

### Formato do Prompt
- **Modo Operacional:** `HOSTNAME#` (ex: `DmOS#`, `DM4610#`, `DM4270#`)
- **Modo Configuração:** `HOSTNAME(config)#` (ex: `DmOS(config)#`)
- **Sub-modos de config:** `HOSTNAME(config-xxx)#` (ex: `(config-bgp-65000)#`, `(config-interface-l3-vlan1)#`)

### Comando para Desabilitar Paginação
```
paginate false
```
Ou persistente em configuração:
```
session paginate false
```
Ou por usuário:
```
user <username> session paginate false
```

### Entrada no Modo de Configuração
```
config                    # Modo terminal (padrão)
config terminal           # Modo terminal explícito
config exclusive          # Modo exclusivo (com lock)
```

### Aplicar Configurações (Commit-based, similar a Junos/ConfD)
```
commit                    # Aplica configuração
commit check              # Valida sem aplicar
commit confirmed <min>    # Commit com rollback automático
commit abort              # Aborta commit pendente
```

### Saída com Keyword `do`
- Em modo de configuração, usar `do` antes de comandos operacionais:
  ```
  DmOS(config)# do show interface link
  ```

### Filtragem de Saída CLI (`|` pipe)
```
| begin <string>          # Começar da linha que contém string
| include <string>        # Mostrar apenas linhas com string
| exclude <string>        # Excluir linhas com string
| count                   # Contar linhas
| csv                     # Saída em formato CSV (para tabelas)
| de-select <columns>     # Remover colunas
| details                 # Mostrar valores default
| save <filename>         # Salvar saída em arquivo
| append <filename>       # Anexar saída a arquivo
| repeat <seconds>        # Repetir comando periodicamente
```

### Suporte a `| display json`
**NÃO SUPORTADO** - O DmOS **não possui** o modificador `| display json`. 
As alternativas são:
- `| csv` para formato CSV
- NETCONF/YANG para saída estruturada XML/JSON
- Parsing manual de texto via TTP templates

### Credenciais Padrão
- **Usuário:** admin
- **Senha:** (vazia)
- **IP padrão:** 192.168.0.25/24

### Acesso
- Console serial: 9600/8/N/1
- SSH (porta 22)
- NETCONF

---

## 1. COMANDOS DE SISTEMA

### Show/Diagnósticos
| Comando | Descrição |
|---------|-----------|
| `show alarm` | Exibe alarmes ativos |
| `show core-dump` | Lista arquivos de core dump |
| `show system cpu` | Uso de CPU (load, por core) |
| `show system cpu detail` | CPU detalhado por processo |
| `show system cpu chassis 1 slot 1 load` | Load de CPU específica |
| `show system cpu chassis 1 slot 1 core 0` | Info de core específico |
| `show system memory` | Informações de memória |
| `show system memory detail` | Memória detalhada por processo |
| `show system memory chassis 1 slot 1` | Memória de slot específico |
| `show cli` | Configurações da sessão CLI atual |
| `show ssh-server public-key` | Chave pública SSH |
| `show assistant-task` | Lista tarefas agendadas |
| `who` | Lista sessões ativas |

### Configuração do Sistema
| Comando | Descrição |
|---------|-----------|
| `hostname <name>` | Define hostname (até 63 caracteres) |
| `session paginate {true\|false}` | Habilita/desabilita paginação |
| `session idle-timeout <seconds>` | Timeout de sessão (0=infinito) |
| `session history <size>` | Tamanho do histórico CLI |
| `display-defaults {true\|false}` | Mostra valores padrão |
| `screen-resize` | Ajusta tamanho da tela |
| `debug {enable\|disable} [link-status]` | Habilita/desabilita debug |

### Gerenciamento de Arquivos/Config
| Comando | Descrição |
|---------|-----------|
| `show running-config` | Exibe config em execução |
| `show running-config <section>` | Config de seção específica (ex: `show running-config aaa`) |
| `save <filename> [<filter>]` | Salva configuração em arquivo |
| `file list` | Lista arquivos do sistema |
| `file show <filename>` | Mostra conteúdo de arquivo |
| `file delete <filename>` | Apaga arquivo |
| `file edit <filename>` | Edita/cria arquivo |
| `compare file <filename>` | Compara running-config com arquivo |
| `copy file <protocol>://<ip> <file>` | Copia arquivo via TFTP/SCP |
| `copy mibs <protocol>://<ip>` | Copia MIBs para host remoto |
| `copy pcap <protocol>://<ip>` | Copia captura pcap |

### Reboot/Firmware
| Comando | Descrição |
|---------|-----------|
| `reboot` | Reinicia o equipamento |
| `reboot-forced` | Reinicia sem verificações |
| `request` | Operações do sistema |

### Diagnósticos de Rede
| Comando | Descrição |
|---------|-----------|
| `ping <ip-address> [count N] [source <ip\|interface>] [vrf <name>]` | Ping IPv4 |
| `ping6 <ipv6-address> [source <ip\|interface>] [vrf <name>]` | Ping IPv6 |
| `traceroute <ip-address> [vrf <name>] [source <ip\|interface>]` | Traceroute IPv4 |
| `traceroute6 <ipv6-address> [vrf <name>]` | Traceroute IPv6 |
| `tcpdump {rx\|tx\|rx-and-tx} [interface <name>] [filter "<expr>"] [save-pcap]` | Captura de pacotes |

---

## 2. COMANDOS DE INTERFACE

### Show Interface
| Comando | Descrição |
|---------|-----------|
| `show interface gigabit-ethernet <c/s/p>` | Status/config de interface GE |
| `show interface ten-gigabit-ethernet <c/s/p>` | Status/config de interface 10GE |
| `show interface twenty-five-g-ethernet <c/s/p>` | Status/config de interface 25GE |
| `show interface forty-gigabit-ethernet <c/s/p>` | Status/config de interface 40GE |
| `show interface hundred-gigabit-ethernet <c/s/p>` | Status/config de interface 100GE |
| `show interface two-hundred-g-ethernet <c/s/p>` | Status/config de interface 200GE |
| `show interface four-hundred-g-ethernet <c/s/p>` | Status/config de interface 400GE |
| `show interface link` | Visão geral de todas interfaces (brief) |
| `show interface link gigabit-ethernet` | Filtrado por tipo de interface |
| `show interface link ten-gigabit-ethernet` | Filtrado por tipo 10GE |
| `show interface <name> statistics` | Contadores de estatísticas |
| `show interface utilization` | Utilização de bandwidth (L1/L2) |
| `show interface utilization <interface-pattern>` | Utilização filtrada |
| `show interface utilization l1` | Apenas bandwidth L1 |
| `show interface utilization l2` | Apenas bandwidth L2 |

**Campos retornados pelo `show interface <type> <id>`:**
- Port admin, Negotiation, Speed, Duplex, Flow-Control, MDIX, FEC, MTU, Description
- Link Status, Speed/Duplex, Flow Control, SNMP ifIndex
- Last physical up time, Last physical down time

**Campos retornados pelo `show interface link`:**
- CHASSIS ID/SLOT ID/PORT ID, Link, Shutdown, Speed, Duplex, Disabled by, Blocked by, Parent LAG

### Configuração de Interface
| Comando | Descrição |
|---------|-----------|
| `interface gigabit-ethernet <c/s/p>` | Configura interface GE |
| `interface ten-gigabit-ethernet <c/s/p>` | Configura interface 10GE |
| `shutdown` | Desabilita interface |
| `no shutdown` | Habilita interface |
| `mtu <value>` | Define MTU |
| `speed <value>` | Define velocidade |
| `duplex {full\|half}` | Define duplex |
| `negotiation {enable\|disable}` | Auto-negociação |
| `flow-control {enable\|disable}` | Flow control |
| `description <text>` | Descrição da interface |

### Interface de Gerenciamento
| Comando | Descrição |
|---------|-----------|
| `interface mgmt <c/s/p>` | Configura interface de gerenciamento |
| `interface mgmt <c/s/p> ipv4 address <ip/mask>` | Define IP de gerenciamento |
| `interface mgmt <c/s/p> vrf <vrf-name>` | Associa VRF à interface mgmt |

### Interface L3
| Comando | Descrição |
|---------|-----------|
| `interface l3 <name>` | Cria interface L3 |
| `interface l3 <name> ipv4 address <ip/mask>` | Atribui endereço IPv4 |
| `interface l3 <name> ipv6 address <ipv6/mask>` | Atribui endereço IPv6 |
| `interface l3 <name> vlan-id <id>` | Associa VLAN à interface L3 |

### Interface Loopback
| Comando | Descrição |
|---------|-----------|
| `interface loopback <id>` | Cria interface loopback |
| `interface loopback <id> ipv4 address <ip/32>` | Endereço IPv4 do loopback |

### Monitor Session (Port Mirroring)
| Comando | Descrição |
|---------|-----------|
| `monitor session <id>` | Cria sessão de monitoramento |
| `monitor session <id> destination interface <name>` | Define porta destino |
| `monitor session <id> source interface <name> [rx\|tx\|all]` | Define porta origem |

---

## 3. COMANDOS MPLS

### MPLS Infra
| Comando | Descrição |
|---------|-----------|
| `mpls infra` | Habilita infraestrutura MPLS |
| `mpls infra lsr-id <loopback>` | Define LSR-ID |
| `mpls infra interface <l3-interface>` | Habilita MPLS na interface |

---

## 4. COMANDOS OSPF

### Configuração OSPF
| Comando | Descrição |
|---------|-----------|
| `router ospf <process-id>` | Cria processo OSPF |
| `router ospf <id> router-id <a.b.c.d>` | Define router-ID |
| `router ospf <id> administrative-status {up\|down}` | Ativa/desativa OSPF |
| `router ospf <id> area <area-id>` | Cria área OSPF |
| `router ospf <id> area <area-id> interface <l3-name>` | Adiciona interface à área |
| `router ospf <id> area <area-id> interface <name> cost <value>` | Define custo |
| `router ospf <id> area <area-id> interface <name> priority <value>` | Define prioridade |
| `router ospf <id> area <area-id> interface <name> passive` | Interface passiva |
| `router ospf <id> area <area-id> interface <name> bfd` | Habilita BFD |
| `router ospf <id> area <area-id> stub` | Área stub |
| `router ospf <id> area <area-id> nssa` | Área NSSA |
| `router ospf <id> redistribute {connected\|static\|bgp}` | Redistribuição |
| `router ospf <id> vrf <vrf-name>` | OSPF em VRF |

### Show OSPF
| Comando | Descrição |
|---------|-----------|
| `show ip ospf neighbor` | Vizinhos OSPF (resumido) |
| `show ip ospf neighbor brief` | Vizinhos OSPF brief |
| `show ip ospf neighbor detail` | Vizinhos OSPF detalhado |
| `show ip ospf neighbor detail <ip> [<process-id>]` | Vizinho específico |
| `show ip ospf database brief` | Database OSPF resumido |
| `show ip ospf database detail` | Database OSPF detalhado |
| `show ip ospf database external brief` | LSAs externos |
| `show ip ospf database external detail` | LSAs externos detalhado |
| `show ip ospf interface` | Interfaces OSPF |
| `show ip ospf interface brief` | Interfaces OSPF resumido |
| `show ip ospf interface detail` | Interfaces OSPF detalhado |
| `clear ospf process <process-id>` | Limpa processo OSPF |

### OSPFv3
| Comando | Descrição |
|---------|-----------|
| `router ospfv3 <process-id>` | Cria processo OSPFv3 |
| `router ospfv3 <id> area <area-id> interface <name>` | Interface OSPFv3 |
| `show ipv6 ospf neighbor` | Vizinhos OSPFv3 |
| `show ipv6 ospf neighbor brief` | Vizinhos OSPFv3 brief |
| `show ipv6 ospf neighbor detail` | Vizinhos OSPFv3 detalhado |
| `show ipv6 ospf database brief` | Database OSPFv3 |
| `show ipv6 ospf database detail` | Database OSPFv3 detalhado |
| `show ipv6 ospf database external brief` | External LSAs |
| `show ipv6 ospf database link` | Link LSAs |
| `clear ospfv3 process <process-id>` | Limpa processo OSPFv3 |

---

## 5. COMANDOS LDP

### Configuração LDP
| Comando | Descrição |
|---------|-----------|
| `mpls ldp lsr-id <loopback-name>` | Define LSR-ID e habilita LDP |
| `mpls ldp lsr-id <loopback> interface <l3-name>` | LDP basic discovery na interface |
| `mpls ldp lsr-id <loopback> interface <name> hello-holdtime <sec>` | Hello holdtime |
| `mpls ldp lsr-id <loopback> interface <name> keep-alive-holdtime <sec>` | Keepalive holdtime |
| `mpls ldp lsr-id <loopback> neighbor targeted <ip>` | LDP extended discovery |
| `mpls ldp lsr-id <loopback> neighbor targeted <ip> hello-holdtime <sec>` | Hello targeted |
| `mpls ldp lsr-id <loopback> neighbor targeted <ip> keep-alive-holdtime <sec>` | Keepalive targeted |
| `mpls ldp lsr-id <loopback> neighbor targeted <ip> password <pwd>` | Senha MD5 |

### Show LDP
| Comando | Descrição |
|---------|-----------|
| `show mpls ldp neighbor` | Sessões LDP (resumo + detalhe) |
| `show mpls ldp neighbor brief` | Sessões LDP resumido |
| `show mpls ldp neighbor detail` | Sessões LDP detalhado |
| `show mpls ldp database` | Base de labels LDP |
| `show mpls ldp database <prefix>` | Labels para prefixo específico |
| `show mpls ldp parameters` | Parâmetros LDP (LSR-ID, modes) |
| `show mpls ldp parameters brief` | Parâmetros LDP resumido |

**Campos do `show mpls ldp neighbor brief`:** Neighbor, LDP-ID, State, Nbr type

**Campos do `show mpls ldp database`:** Network Prefix, UpStream LSR-ID, Label, DownStream LSR-ID, Label, State (A/NS)

---

## 6. COMANDOS VPLS

### Configuração VPLS
| Comando | Descrição |
|---------|-----------|
| `mpls l2vpn vpls-group <name>` | Cria grupo VPLS |
| `mpls l2vpn vpls-group <name> vpn <name>` | Cria VPN VPLS |
| `mpls l2vpn vpls-group <name> vpn <name> description <text>` | Descrição |
| `mpls l2vpn vpls-group <name> vpn <name> vfi` | Virtual Forwarding Instance |
| `mpls l2vpn vpls-group <name> vpn <name> vfi administrative-status {up\|down}` | Admin status VFI |
| `mpls l2vpn vpls-group <name> vpn <name> vfi neighbor <ip>` | Neighbor VPLS |
| `mpls l2vpn vpls-group <name> vpn <name> vfi neighbor <ip> pw-id <id>` | PW-ID |
| `mpls l2vpn vpls-group <name> vpn <name> vfi neighbor <ip> administrative-status {up\|down}` | Admin status neighbor |
| `mpls l2vpn vpls-group <name> vpn <name> bridge-domain id <id>` | Bridge domain |
| `mpls l2vpn vpls-group <name> vpn <name> access-interface <name>` | Interface de acesso |

### Show VPLS
| Comando | Descrição |
|---------|-----------|
| `show mpls l2vpn vpls brief` | VPLS resumido |
| `show mpls l2vpn vpls detail` | VPLS detalhado |

---

## 7. COMANDOS VPWS

### Configuração VPWS
| Comando | Descrição |
|---------|-----------|
| `mpls l2vpn vpws-group <name>` | Cria grupo VPWS |
| `mpls l2vpn vpws-group <name> vpn <name>` | Cria VPN VPWS |
| `mpls l2vpn vpws-group <name> vpn <name> neighbor <ip>` | Neighbor VPWS |
| `mpls l2vpn vpws-group <name> vpn <name> neighbor <ip> pw-id <id>` | PW-ID |
| `mpls l2vpn vpws-group <name> vpn <name> neighbor <ip> pw-type {ethernet\|vlan} [<vlan-id>]` | Tipo de PW |
| `mpls l2vpn vpws-group <name> vpn <name> access-interface <name>` | Interface de acesso |
| `mpls l2vpn vpws-group <name> vpn <name> qinq` | Modo QinQ |
| `mpls l2vpn vpws-group <name> vpn <name> qinq neighbor <ip> pw-type vlan <id>` | QinQ neighbor |
| `mpls l2vpn vpws-group <name> vpn <name> qinq access-interface <name>` | QinQ acesso |
| `mpls l2vpn vpws-group <name> vpn <name> qinq access-interface <name> encapsulation dot1q <vlans>` | Encapsulamento |

### Show VPWS
| Comando | Descrição |
|---------|-----------|
| `show mpls l2vpn vpws brief` | VPWS resumido |
| `show mpls l2vpn vpws detail` | VPWS detalhado |

---

## 8. COMANDOS LLDP

### Configuração LLDP
| Comando | Descrição |
|---------|-----------|
| `lldp` | Habilita LLDP globalmente |
| `lldp interface <name>` | Configura LLDP na interface |
| `lldp interface <name> administrative-status {tx-and-rx\|tx-only\|rx-only\|disabled}` | Status admin |
| `lldp msg-tx-interval <seconds>` | Intervalo de transmissão |
| `lldp msg-tx-hold-multiplier <value>` | Multiplicador TTL |

### Show LLDP
| Comando | Descrição |
|---------|-----------|
| `show lldp neighbor` | Vizinhos LLDP |
| `show lldp neighbor brief` | Vizinhos LLDP resumido |
| `show lldp neighbor detail` | Vizinhos LLDP detalhado |
| `show lldp interface` | Status LLDP por interface |
| `show lldp statistics` | Estatísticas LLDP |

---

## 9. COMANDOS DE ROTEAMENTO (IP Route)

### Show Routes IPv4
| Comando | Descrição |
|---------|-----------|
| `show ip route` | Tabela de rotas IPv4 (FIB) |
| `show ip route bgp` | Rotas BGP |
| `show ip route connected` | Rotas conectadas |
| `show ip route static` | Rotas estáticas |
| `show ip route ospf` | Rotas OSPF |
| `show ip route summary` | Resumo da tabela de rotas |
| `show ip route destination <ip/mask>` | Rota específica |
| `show ip route vrf <name>` | Rotas de VRF específica |
| `show ip rib` | RIB IPv4 (Routing Information Base) |
| `show ip rib bgp` | RIB filtrada por BGP |
| `show ip rib connected` | RIB filtrada por conectadas |
| `show ip rib ospf` | RIB filtrada por OSPF |
| `show ip rib static` | RIB filtrada por estáticas |
| `show ip rib destination <ip/mask>` | RIB rota específica |
| `show ip rib vrf <name>` | RIB de VRF |
| `show ip fib brief` | FIB IPv4 com estado |
| `show ip fib vrf all brief` | FIB de todas VRFs |
| `show ip fib brief network <ip/mask>` | FIB filtrada por rede |
| `show ip fib brief state {active\|inactive\|installing\|pending}` | FIB por estado |

### Show Routes IPv6
| Comando | Descrição |
|---------|-----------|
| `show ipv6 route` | Tabela de rotas IPv6 |
| `show ipv6 route bgp` | Rotas BGP IPv6 |
| `show ipv6 route connected` | Conectadas IPv6 |
| `show ipv6 route static` | Estáticas IPv6 |
| `show ipv6 route ospf` | OSPF IPv6 |
| `show ipv6 route summary` | Resumo IPv6 |
| `show ipv6 route destination <ipv6/mask>` | Rota específica |
| `show ipv6 route vrf <name>` | Rotas IPv6 de VRF |
| `show ipv6 rib` | RIB IPv6 |

### Rotas Estáticas
| Comando | Descrição |
|---------|-----------|
| `router static address-family ipv4 <net/mask> next-hop <ip>` | Rota estática IPv4 |
| `router static address-family ipv4 <net/mask> black-hole` | Black-hole IPv4 |
| `router static vrf <name> address-family ipv4 <net/mask> next-hop <ip>` | Rota em VRF |
| `router static address-family ipv6 <net/mask> next-hop <ipv6>` | Rota estática IPv6 |

---

## 10. COMANDOS LAG (Link-Aggregation)

### Configuração LAG
| Comando | Descrição |
|---------|-----------|
| `link-aggregation lag <id>` | Cria LAG |
| `link-aggregation lag <id> mode {static\|lacp}` | Define modo (static/LACP) |
| `link-aggregation lag <id> interface <name>` | Adiciona membro à LAG |
| `link-aggregation lag <id> interface <name> lacp-mode {active\|passive}` | Modo LACP |
| `link-aggregation lag <id> minimum-active-links <number>` | Links ativos mínimos |
| `link-aggregation lag <id> maximum-active-links <number>` | Links ativos máximos |
| `link-aggregation lag <id> mc-lag redundancy-group <id>` | MC-LAG |

### Show LAG
| Comando | Descrição |
|---------|-----------|
| `show link-aggregation brief` | LAGs resumido (ID, State, Mode, ifIndex) |
| `show link-aggregation interfaces` | Membros de LAGs e status |
| `show link-aggregation mc-lag` | Status MC-LAG |
| `show link-aggregation lacp brief` | Info LACP resumido |
| `show link-aggregation lacp detail` | Info LACP detalhado |

**Campos do `show link-aggregation brief`:** LAG ID, State (up/down/MC-LAG standby), Mode (static/lacp), SNMP ifIndex, Description

**Campos do `show link-aggregation interfaces`:** LAG ID, Interface Name, Oper Status, Aggregation Status (active/inactive), LACP Status

---

## 11. COMANDOS VPN/VRF

### Configuração VRF
| Comando | Descrição |
|---------|-----------|
| `vrf <name>` | Cria VRF |
| `vrf <name> rd <route-distinguisher>` | Route Distinguisher |
| `vrf <name> route-target import <rt>` | Import RT |
| `vrf <name> route-target export <rt>` | Export RT |

### Show VRF
| Comando | Descrição |
|---------|-----------|
| `show vrf` | Lista VRFs |

---

## 12. COMANDOS MAC ADDRESS

### Show MAC
| Comando | Descrição |
|---------|-----------|
| `show mac-address-table` | Tabela MAC completa |
| `show mac-address-table brief` | Tabela MAC resumida |
| `show mac-address-table count` | Contagem de MACs |
| `show mac-address-table vlan <id>` | MACs por VLAN |
| `show mac-address-table interface <name>` | MACs por interface |
| `show mac-address-table address <mac>` | MAC específico |

### Configuração MAC
| Comando | Descrição |
|---------|-----------|
| `mac-address-table aging-time <seconds>` | Tempo de aging (default: 600) |
| `mac-address-table static <mac> vlan <id> interface <name>` | MAC estático |
| `clear mac address-table` | Limpa tabela MAC |

---

## 13. COMANDOS ARP

### Show ARP (Host Table)
| Comando | Descrição |
|---------|-----------|
| `show ip host-table brief` | Tabela ARP completa |
| `show ip host-table vrf all brief` | ARP de todas as VRFs |
| `show ip host-table vrf <name> brief` | ARP de VRF específica |
| `show ip host-table brief address <ip>` | Filtrar por IP |
| `show ip host-table brief mac <mac-address>` | Filtrar por MAC |
| `show ip host-table brief type {dynamic\|local\|static}` | Filtrar por tipo |
| `show ipv6 host-table brief` | Tabela neighbor IPv6 |
| `show ipv6 host-table vrf all brief` | IPv6 neighbors de todas VRFs |

**Campos:** VRF-name, Address, MAC, Logical interface, Physical interface, Type

### Clear ARP
| Comando | Descrição |
|---------|-----------|
| `clear ip host-table` | Limpa tabela ARP |
| `clear ip host-table intf <l3-interface>` | Limpa por interface |
| `clear ip host-table vrf {<name>\|all}` | Limpa por VRF |
| `clear ip host-table ip-address <ip>` | Limpa entrada específica |

---

## 14. COMANDOS BGP

### Configuração BGP
| Comando | Descrição |
|---------|-----------|
| `router bgp <as-number>` | Cria processo BGP |
| `router bgp <as> router-id <ip>` | Define router-ID BGP |
| `router bgp <as> neighbor <ip>` | Cria vizinho BGP |
| `router bgp <as> neighbor <ip> remote-as <as>` | AS remoto |
| `router bgp <as> neighbor <ip> next-hop-self` | Next-hop self |
| `router bgp <as> neighbor <ip> password <pwd>` | Senha MD5 |
| `router bgp <as> neighbor <ip> update-source <ip>` | Source de updates |
| `router bgp <as> neighbor <ip> description <text>` | Descrição |
| `router bgp <as> neighbor <ip> route-reflector {client\|non-client}` | Route reflector |
| `router bgp <as> neighbor <ip> route-policy <name>` | Route policy |
| `router bgp <as> neighbor <ip> remove-private-as {remove\|none\|remove-all\|replace\|replace-all}` | Remove private AS |
| `router bgp <as> neighbor <ip> maximum-prefix <limit>` | Limite de prefixos |
| `router bgp <as> neighbor <ip> maximum-prefix-action {drop\|warn}` | Ação no limite |
| `router bgp <as> address-family {ipv4\|ipv6} unicast` | Address family |
| `router bgp <as> address-family ipv4 unicast network <prefix>` | Anuncia rede |
| `router bgp <as> address-family ipv4 unicast redistribute {connected\|static\|ospf}` | Redistribuição |
| `router bgp <as> vrf <name>` | BGP em VRF |
| `router bgp <as> vrf <name> address-family {ipv4\|ipv6} unicast` | AF em VRF |
| `router bgp <as> vrf <name> address-family ipv4 unicast network <prefix>` | Rede em VRF |
| `router bgp <as> vrf <name> address-family ipv4 unicast redistribute {connected\|static\|ospf}` | Redistribuição VRF |
| `router bgp <as> route-policy <name>` | Cria route policy |
| `router bgp <as> route-policy <name> import-route-map <rmap>` | Import route-map |
| `router bgp <as> route-policy <name> export-route-map <rmap>` | Export route-map |
| `router bgp <as> route-map <name> <seq>` | Cria route-map |

### Show BGP
| Comando | Descrição |
|---------|-----------|
| `show ip bgp summary` | Resumo BGP |
| `show ip bgp neighbor` | Vizinhos BGP |
| `show ip bgp neighbor brief` | Vizinhos BGP resumido |
| `show ip bgp neighbor detail` | Vizinhos BGP detalhado |
| `show ip bgp route` | Rotas BGP |
| `show ip bgp vrf <name> summary` | BGP summary de VRF |
| `show ip bgp vrf <name> neighbor` | Vizinhos BGP de VRF |

### Clear BGP
| Comando | Descrição |
|---------|-----------|
| `clear bgp neighbor` | Reinicia todos vizinhos BGP |
| `clear bgp neighbor ip <ip>` | Reinicia vizinho específico |
| `clear bgp vrf <name> neighbor` | Reinicia vizinhos de VRF |
| `clear bgp soft` | Soft reset BGP |
| `clear bgp soft ip <ip>` | Soft reset de vizinho |
| `clear bgp vrf <name> soft` | Soft reset em VRF |

---

## 15. COMANDOS DE CONFIGURAÇÃO

### VLAN
| Comando | Descrição |
|---------|-----------|
| `dot1q vlan <id>` | Cria VLAN |
| `dot1q vlan <id> interface <name>` | Adiciona interface à VLAN |
| `dot1q vlan <id> interface <name> tagged` | Interface tagged |
| `dot1q vlan <id> interface <name> untagged` | Interface untagged |
| `show running-config dot1q` | Config de VLANs |

### Spanning-Tree
| Comando | Descrição |
|---------|-----------|
| `spanning-tree` | Config STP |
| `spanning-tree mode {rstp\|mstp}` | Modo STP |
| `spanning-tree bridge-priority <0-61440>` | Prioridade |
| `spanning-tree interface <name> cost <value>` | Custo na interface |
| `spanning-tree interface <name> edge-port` | Edge port |
| `spanning-tree interface <name> bpdu-guard` | BPDU guard |
| `show spanning-tree` | Status STP |
| `show spanning-tree brief` | STP resumido |
| `show spanning-tree detail` | STP detalhado |
| `show spanning-tree extensive` | STP extensivo |

### AAA/Segurança
| Comando | Descrição |
|---------|-----------|
| `aaa authentication user <username> password <password>` | Cria usuário |
| `aaa authentication user <username> group {admin\|config\|audit}` | Define grupo |

### SNMP
| Comando | Descrição |
|---------|-----------|
| `snmp agent enabled` | Habilita SNMP |
| `snmp agent version {v1\|v2c\|v3}` | Versão SNMP |
| `snmp community <name>` | Cria comunidade |

### NTP
| Comando | Descrição |
|---------|-----------|
| `ntp server <ip>` | Configura servidor NTP |
| `show ntp` | Status NTP |

### BFD
| Comando | Descrição |
|---------|-----------|
| `show bfd session brief` | Sessões BFD |

### RSVP
| Comando | Descrição |
|---------|-----------|
| `mpls rsvp` | Habilita RSVP |
| `mpls rsvp interface <name>` | RSVP na interface |
| `mpls rsvp tunnel <name>` | Cria túnel RSVP |

### Counters
| Comando | Descrição |
|---------|-----------|
| `show counters` | User-defined counters |
| `show counters ingress` | Counters ingress |
| `show counters egress` | Counters egress |
| `show counters ingress id <id>` | Counter específico |
| `clear counters` | Limpa counters |
| `clear statistics <interface>` | Limpa estatísticas |

### Link Flap Detection
| Comando | Descrição |
|---------|-----------|
| `link-flap interface <name>` | Habilita LFD |
| `show link-flap` | Status LFD |

### Backup Link
| Comando | Descrição |
|---------|-----------|
| `backup-link <id>` | Cria par backup-link |
| `show backup-link` | Status backup-link |

### Identificação da Plataforma
| Comando | Descrição |
|---------|-----------|
| `show platform` | Informações da plataforma: modelo, serial, software, firmware, uptime, MAC |

**Campos retornados pelo `show platform`:**
- Product Name, Description, Serial Number, Hardware Rev
- Software (versão DmOS), Firmware, Uptime
- System MAC, Chassis ID, Slots, Temperature, CPU Load, Memory Usage

> **IMPORTANTE:** O Datacom DmOS **não possui** o comando `show version`. 
> Para identificação de vendor/plataforma, use `show platform`.

### Hardware/Ambiente
| Comando | Descrição |
|---------|-----------|
| `show inventory` | Inventário detalhado de hardware (slots, módulos) |
| `show environment` | Temperatura, fans, PSU |

---

## COMPORTAMENTOS ESPECIAIS DO CLI

1. **Commit-based Configuration:** Todas mudanças de config precisam de `commit` para serem aplicadas
2. **Candidate Config:** Edições são feitas no candidate-config, não diretamente no running-config
3. **Config Exclusive:** `config exclusive` bloqueia edição por outros usuários
4. **Rollback:** `commit confirmed <minutes>` faz rollback automático se não confirmado
5. **No Form:** `no <command>` reverte configuração ao default
6. **Keyword `do`:** Permite executar comandos operacionais no modo de configuração
7. **Autocompletion:** TAB completa comandos, SPACE resolve automaticamente
8. **Comments:** `!` e `#` são interpretados como comentários
9. **Pipe `|`:** Usado para filtros de saída (include, exclude, begin, count, csv, etc.)
10. **Naming Convention:** Interfaces usam formato `<type>-chassis/slot/port` (ex: `gigabit-ethernet-1/1/1`)
11. **Interface Types:** gigabit-ethernet, ten-gigabit-ethernet, twenty-five-g-ethernet, forty-gigabit-ethernet, hundred-gigabit-ethernet, two-hundred-g-ethernet, four-hundred-g-ethernet
12. **LAG Reference:** `lag-<id>` (ex: `lag-1`)
13. **L3 Interface Reference:** `l3-<name>` (ex: `l3-vlan100`)
14. **Mgmt Interface Reference:** `mgmt-<c>/<s>/<p>` (ex: `mgmt-1/1/1`)
15. **Sem suporte a JSON output no CLI** - usar NETCONF/YANG para saída estruturada

---

## NOTAS PARA TTP TEMPLATES

### Padrões de Saída para Parsing
1. **show interface link** - Formato tabular com cabeçalho fixo
2. **show link-aggregation brief** - Formato tabular 
3. **show ip route / show ipv6 route** - Format tipo "Type Dest Next-hop Age AD Metric Interface"
4. **show ip host-table brief** - Tabular: VRF-name, Address, MAC, Logical/Physical interface, Type
5. **show ip fib brief** - Tabular: VRF-name, Network, Next-hop, Logical-interface, State
6. **show mpls ldp neighbor brief** - Tabular: Neighbor, LDP-ID, State, Nbr type
7. **show mpls ldp database** - Tabular: Network Prefix, UpStream LSR-ID, Label, DownStream LSR-ID, Label, State
8. **show ip ospf neighbor brief** - Tabular: Neighbor-ID, Pri, State, Interface-address, Interface-name
9. **show ip bgp summary** - Tabular com informação de neighbors
10. **show interface <type> <id>** - Key:value pairs com seções Configuration/Status
