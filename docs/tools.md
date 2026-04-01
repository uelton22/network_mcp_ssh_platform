# MCP Tools Reference

Documentação de todas as tools disponíveis no servidor MCP da plataforma Network MCP Platform.
**Total: 34 tools** | Compatíveis com Huawei VRP e Datacom DmOS, salvo indicação contrária.

> **Parâmetros comuns** disponíveis em todas as tools:
> - `device` _(str, obrigatório)_ — IP ou hostname do equipamento
> - `vendor` _(str, opcional)_ — Forçar vendor: `"huawei"` ou `"datacom"`. Se omitido, auto-detectado.
> - `username` / `password` _(str, opcionais)_ — Credenciais SSH. Se omitidos, usa as configuradas no servidor.
> - `limit` _(int, opcional, quando disponível)_ — Limita o número de itens retornados.

### Compatibilidade por vendor

| Legenda | Significado |
|---------|-------------|
| Huawei + Datacom | Funciona nos dois vendors |
| Apenas Datacom | Retorna erro explícito em Huawei |
| Huawei + Datacom* | Funciona nos dois, mas com limitações (ver nota da tool) |

---

## 1. Device (Informacoes do Equipamento)

### `get_device_info` — Huawei + Datacom
Retorna identificação do equipamento: hostname, modelo, versão de firmware, serial e uptime.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |

---

### `get_device_config` — Huawei + Datacom
Retorna a configuração em execução do equipamento. Suporta filtragem por seção.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |
| `section` | str | nao | Nome da seção para filtrar (ex: `"interface"`, `"bgp"`) |

---

### `get_full_device_state` — Huawei + Datacom
Coleta o estado completo do equipamento em uma única chamada: interfaces, rotas, BGP, OSPF, MPLS, LLDP, ARP, MAC, VLANs, serviços L3VPN/VPLS/VPWS e inventário.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |

> Executa todas as coletas em paralelo via `asyncio.gather()` com tolerância a falhas parciais.

---

## 2. Interfaces

### `get_interfaces` — Huawei + Datacom
Lista todas as interfaces com status (up/down), velocidade, endereço IP e descrição.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |
| `limit` | int | nao | Máximo de interfaces retornadas |

---

### `get_interface_detail` — Huawei + Datacom
Retorna informações detalhadas de uma interface específica: largura de banda, MTU, tipo de mídia, MAC address.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |
| `interface` | str | sim | Nome exato da interface (ex: `"GigabitEthernet0/0/1"`) |

---

### `get_interface_counters` — Huawei + Datacom
Retorna contadores de tráfego de uma interface: pacotes, octetos, erros, descartes e utilização.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |
| `interface` | str | sim | Nome exato da interface |

---

## 3. LAG / Eth-Trunk

### `get_lag_summary` — Huawei + Datacom
Lista todos os grupos LAG/Eth-Trunk com quantidade de membros, modo LACP e status.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |
| `limit` | int | nao | Máximo de LAGs retornados |

---

### `get_lag_members` — Huawei + Datacom
Retorna os membros de um LAG/Eth-Trunk específico com status individual e estado LACP.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |
| `lag_id` | str | sim | Identificador do LAG (ex: `"1"`, `"Eth-Trunk1"`) |
| `limit` | int | nao | Máximo de membros retornados |

---

## 4. Camada 2 (L2)

### `get_mac_table` — Huawei + Datacom
Retorna a tabela de endereços MAC. Suporta filtragem por VLAN.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |
| `vlan` | int | nao | Filtrar por ID de VLAN |
| `limit` | int | nao | Máximo de entradas retornadas |

---

### `get_arp_table` — Huawei + Datacom
Retorna a tabela ARP com mapeamentos IP-MAC. Suporta filtragem por VRF.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |
| `vrf` | str | nao | Nome do VRF (padrão: `"default"`) |
| `limit` | int | nao | Máximo de entradas retornadas |

---

### `get_vlan_table` — Huawei + Datacom
Lista todas as VLANs do equipamento com interfaces tagged/untagged e status.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |
| `limit` | int | nao | Máximo de VLANs retornadas |

---

### `get_lldp_neighbors` — Huawei + Datacom
Lista os vizinhos LLDP com dispositivo remoto, interface, chassis ID e capacidades.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |
| `limit` | int | nao | Máximo de vizinhos retornados |

---

## 5. Roteamento

### `get_ospf_neighbors` — Huawei + Datacom
Lista todos os vizinhos OSPF com estado, router ID, interface, área e dead timer.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |
| `limit` | int | nao | Máximo de vizinhos retornados |

---

### `get_bgp_peers` — Huawei + Datacom
Lista todos os peers BGP com estado, número de AS, uptime e contagem de prefixos.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |
| `limit` | int | nao | Máximo de peers retornados |

---

### `get_bgp_routes` — Huawei + Datacom*
Retorna a tabela de roteamento BGP com prefixos, next-hops, AS path, comunidades e flag de melhor rota.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |
| `limit` | int | nao | Máximo de rotas retornadas |

> **Limitação Datacom:** firmware 11.4.x (ex: DM4770) não suporta o comando — retorna lista vazia sem erro.

---

### `get_routing_table` — Huawei + Datacom
Retorna a tabela de roteamento completa, com suporte a filtragem por VRF.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |
| `vrf` | str | nao | Nome do VRF (padrão: `"default"`) |
| `limit` | int | nao | Máximo de rotas retornadas |

---

## 6. MPLS

### `get_mpls_ldp_sessions` — Huawei + Datacom
Lista todas as sessões LDP MPLS com endereço do peer, estado, tipo de sessão e uptime.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |
| `limit` | int | nao | Máximo de sessões retornadas |

---

## 7. Servicos L3VPN / MPLS-TE

### `get_vpls_services` — Huawei + Datacom*
Lista os serviços VPLS com peers, bridge domain, MTU, sinalização e status.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |
| `limit` | int | nao | Máximo de serviços retornados |

> **Limitação:** Retorna vazio se o equipamento não tiver VPLS configurado. Mais comum em Datacom.

---

### `get_vpws_services` — Huawei + Datacom*
Lista todos os serviços VPWS/pseudowire com peer, PW ID, tipo e status operacional.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |
| `limit` | int | nao | Máximo de serviços retornados |

> **Limitação:** Retorna vazio se o equipamento não tiver VPWS configurado. Mais comum em Datacom.

---

### `get_vpn_instances` — Huawei + Datacom*
Lista todas as instâncias VPN/VRF com route distinguisher, route targets e interfaces associadas.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |
| `limit` | int | nao | Máximo de instâncias retornadas |

> **Limitação:** Estrutura do output varia entre vendors (Datacom: L3VPN, Huawei: VPN-instance). Retorna vazio se não houver VPN configurada.

---

## 8. Inventario e Status

### `get_device_inventory` — Huawei + Datacom
Retorna o inventário de hardware: chassis, módulos, transceivers (SFPs), FANs e PSUs. Inclui vendor, serial e part number de cada transceiver.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |

---

### `get_interface_utilization` — Apenas Datacom
Retorna a utilização de banda L1/L2 por interface em bps (RX/TX). Suporta filtragem por nome de interface.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |
| `interface` | str | nao | Filtrar por nome de interface (substring) |

> Retorna erro informativo em Huawei. Para Huawei, use `get_interfaces` que inclui campos InUti/OutUti.

---

### `get_device_status` — Huawei + Datacom
Retorna o status operacional do equipamento: uso de CPU, memória e ambiente (temperatura, FANs, PSUs).

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |

> Retorna saída bruta para interpretação por humano ou IA.

---

## 9. Topologia

### `get_network_topology` — Huawei + Datacom
Constrói um mapa de topologia de rede coletando vizinhos LLDP de múltiplos dispositivos em paralelo. Retorna a topologia como nós (`nodes`) e enlaces (`links`).

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `devices` | list[str] | sim | Lista de IPs/hostnames dos equipamentos |

**Retorno:**
```json
{
  "devices_queried": 4,
  "nodes": [{ "device": "...", "hostname": "...", "model": "..." }],
  "links": [{ "source_device": "...", "source_interface": "...", "target_device": "...", "target_interface": "..." }],
  "link_count": 12,
  "collected_at": "2026-03-07T10:00:00Z"
}
```

---

## 10. Diagnostico

### `ping` — Huawei + Datacom
Executa um ping a partir do equipamento de rede para um IP destino.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP do equipamento que executará o ping |
| `target` | str | sim | IP destino do ping |
| `count` | int | nao | Número de pacotes (padrão: 5) |

---

### `traceroute` — Huawei + Datacom
Executa um traceroute a partir do equipamento de rede para um IP destino.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP do equipamento que executará o traceroute |
| `target` | str | sim | IP destino do traceroute |

---

## 11. Comandos CLI

### `run_command` — Huawei + Datacom
Executa um único comando CLI no equipamento e retorna a saída bruta.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |
| `command` | str | sim | Comando CLI a executar |

> Útil para diagnóstico rápido ou coleta de saídas não cobertas pelas tools estruturadas.

---

### `run_commands` — Huawei + Datacom
Executa múltiplos comandos CLI sequencialmente e retorna todas as saídas.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |
| `commands` | list[str] | sim | Lista de comandos CLI a executar |

---

### `backup_config` — Huawei + Datacom
Faz backup da configuração em execução completa do equipamento.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |

---

## 12. Descoberta de Vendor

### `detect_device_vendor` — Huawei + Datacom
Auto-detecta o vendor de um equipamento usando SSH banner, prompt e fingerprinting de comandos.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |

**Retorno:** `{ "device": "...", "vendor": "huawei" | "datacom" }`

---

### `bulk_detect_vendors` — Huawei + Datacom
Auto-detecta o vendor de múltiplos equipamentos em paralelo.

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `devices` | list[str] | sim | Lista de IPs/hostnames |

**Retorno:** `{ "results": [{ "device": "...", "vendor": "..." }, ...] }`

---

## 13. Workflows (Multi-step)

Tools de diagnóstico que executam múltiplas etapas automaticamente e retornam relatórios consolidados.

### `lag_diagnostics` — Huawei + Datacom
Diagnóstico completo de LAGs. Automaticamente:
1. Coleta todos os LAGs e seus membros
2. Identifica LAGs com membros DOWN ou status degradado
3. Coleta contadores de tráfego para cada interface de membro com problema

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |

**Retorno:** Relatório consolidado com sumário de saúde, LAGs afetados e contadores de erro.

---

### `bgp_health_check` — Huawei + Datacom
Health check completo de BGP. Automaticamente:
1. Coleta todos os peers BGP e seus estados
2. Identifica peers que não estão em estado `Established`
3. Executa ping para cada peer não estabelecido para verificar alcançabilidade

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |
| `ping_down_peers` | bool | nao | Executar ping nos peers com problema (padrão: `true`) |

**Retorno:** Relatório consolidado com peers afetados, diagnóstico e resultado dos pings.

---

### `interface_diagnostics` — Huawei + Datacom
Diagnóstico completo de uma interface específica. Coleta em paralelo:
1. Detalhes da interface (status, velocidade, MTU, IP, MAC)
2. Contadores de tráfego (erros, descartes, pacotes in/out)
3. Vizinho LLDP nessa interface (conectividade física)
4. Vizinhos OSPF usando essa interface

| Parâmetro | Tipo | Obrigatorio | Descricao |
|-----------|------|-------------|-----------|
| `device` | str | sim | IP ou hostname |
| `interface` | str | sim | Nome da interface a diagnosticar |

**Retorno:** Relatório consolidado com sumário de saúde e diagnóstico.

---

## Resumo por Categoria

| Categoria | Tools | Total | Compatibilidade |
|-----------|-------|-------|-----------------|
| Device | `get_device_info`, `get_device_config`, `get_full_device_state` | 3 | Huawei + Datacom |
| Interfaces | `get_interfaces`, `get_interface_detail`, `get_interface_counters` | 3 | Huawei + Datacom |
| LAG | `get_lag_summary`, `get_lag_members` | 2 | Huawei + Datacom |
| Camada 2 | `get_mac_table`, `get_arp_table`, `get_vlan_table`, `get_lldp_neighbors` | 4 | Huawei + Datacom |
| Roteamento | `get_ospf_neighbors`, `get_bgp_peers`, `get_routing_table` | 3 | Huawei + Datacom |
| Roteamento | `get_bgp_routes` | 1 | Huawei + Datacom* |
| MPLS | `get_mpls_ldp_sessions` | 1 | Huawei + Datacom |
| Servicos | `get_vpls_services`, `get_vpws_services`, `get_vpn_instances` | 3 | Huawei + Datacom* |
| Inventario | `get_device_inventory`, `get_device_status` | 2 | Huawei + Datacom |
| Inventario | `get_interface_utilization` | 1 | Apenas Datacom |
| Topologia | `get_network_topology` | 1 | Huawei + Datacom |
| Diagnostico | `ping`, `traceroute` | 2 | Huawei + Datacom |
| CLI | `run_command`, `run_commands`, `backup_config` | 3 | Huawei + Datacom |
| Descoberta | `detect_device_vendor`, `bulk_detect_vendors` | 2 | Huawei + Datacom |
| Workflows | `lag_diagnostics`, `bgp_health_check`, `interface_diagnostics` | 3 | Huawei + Datacom |
| **Total** | | **34** | |

> `*` = Funciona nos dois vendors, mas pode retornar vazio dependendo da configuração ou versão de firmware. Ver nota individual de cada tool.
