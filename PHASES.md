# Fases do Projeto — Network Digital Twin Platform

> Atualize este arquivo conforme o progresso do projeto.
> Marque `[x]` nos itens concluídos.

---

## Fase 0 — Fundação e Arquitetura

> Objetivo: Projetar o sistema completo antes de escrever código.

- [x] Análise do domínio (discucao_ia.md)
- [x] Análise CLI Huawei (Huawei_Command_Reference.pdf)
- [x] Análise CLI Datacom (datacom_command_reference.pdf)
- [x] Arquitetura do sistema (system-architecture.md)
- [x] Arquitetura SSH Engine (ssh-engine.md)
- [x] Arquitetura Vendor Drivers (vendor-drivers.md)
- [x] Catálogo MCP Tools — 77 tools definidas (mcp-tools.md)
- [x] Digital Twin Model — 15+ modelos (digital-twin-model.md)
- [x] Estratégia TDD (tdd-strategy.md)
- [x] ADRs (6 decisões arquiteturais)
- [x] Knowledge base Huawei (70+ comandos)
- [x] Knowledge base Datacom (60+ comandos)
- [x] Development Guidelines
- [x] Cursor Rules (16 rules)
- [x] Cursor Skills (10 skills)
- [x] README.md
- [x] PHASES.md
- [x] Arquitetura Vendor Auto-Detection (vendor-discovery.md)
- [x] ADR-006 — Vendor Auto-Detection Strategy
- [x] Docker setup (Dockerfile + docker-compose)
- [x] pyproject.toml com dependências
- [x] .env.example
- [x] Inicializar repositório Git

---

## Fase 1 — Infraestrutura Core

> Objetivo: Construir a base do projeto — Docker, modelos, SSH engine, estrutura de módulos.

### 1.1 Setup do Projeto
- [x] Dockerfile otimizado (multi-stage)
- [x] docker-compose.yml (app + redis)
- [x] docker-compose.dev.yml (hot-reload)
- [x] pyproject.toml com todas as dependências
- [x] Configuração Ruff (linting)
- [x] Configuração mypy (type checking)
- [x] Configuração pytest
- [x] .env.example com todas as variáveis
- [x] Estrutura de diretórios `src/` completa (55 arquivos Python)
- [ ] CI básico (lint + tests) — pendente (GitHub Actions)

### 1.2 Modelos de Dados (Pydantic)
- [x] `src/models/base.py` — NetworkModel (base)
- [x] `src/models/device.py` — Device, DeviceInfo, DeviceStatus
- [x] `src/models/interface.py` — Interface, InterfaceCounters, InterfaceDetail
- [x] `src/models/lag.py` — LAG, LAGMember
- [x] `src/models/routing.py` — Route, OSPFNeighbor, OSPFProcess
- [x] `src/models/bgp.py` — BGPPeer, BGPRoute, BGPInstance
- [x] `src/models/mpls.py` — LDPSession, MPLSLSP, MPLSConfig
- [x] `src/models/services.py` — VPLSService, VPWSService, VPNInstance, NetworkService, ServiceEndpoint
- [x] `src/models/lldp.py` — LLDPNeighbor
- [x] `src/models/l2.py` — MACEntry, ARPEntry, VLAN
- [x] `src/models/topology.py` — Link, NetworkTopology (com BFS)
- [x] `src/models/inventory.py` — DeviceInventory, InventoryModule
- [x] `src/models/state.py` — DeviceState (aggregate)
- [x] Testes de validação dos modelos (211 testes)

### 1.3 SSH Engine
- [x] `src/ssh_engine/connection/pool.py` — Connection Pool (LRU, idle timeout)
- [x] `src/ssh_engine/connection/manager.py` — Connection Manager (rate limiting)
- [x] `src/ssh_engine/session/initializer.py` — Session Init (pager disable)
- [x] `src/ssh_engine/command/executor.py` — Command Executor (Scrapli)
- [x] `src/ssh_engine/command/retry.py` — Retry Handler (tenacity)
- [x] `src/ssh_engine/command/timeout.py` — Timeout Manager
- [x] `src/ssh_engine/cli/prompt_handler.py` — Prompt Detection
- [x] `src/ssh_engine/cli/pager_handler.py` — Pagination Handler
- [x] `src/ssh_engine/cli/anti_lock.py` — Anti-Lock Mechanism
- [x] `src/ssh_engine/output/processor.py` — Output Cleaner
- [x] `src/ssh_engine/output/stream_parser.py` — Stream Parser
- [x] `src/ssh_engine/engine.py` — SSHEngine facade
- [x] `src/ssh_engine/models.py` — Credentials, Config, RateLimiter
- [x] Testes unitários do SSH Engine (26 testes)

### 1.4 Vendor Discovery Engine
- [x] `src/discovery/vendor_resolver.py` — Orquestrador principal (4-stage pipeline)
- [x] `src/discovery/banner_detector.py` — Stage 1: Socket TCP banner detection
- [x] `src/discovery/prompt_detector.py` — Stage 2: AsyncSSH prompt analysis
- [x] `src/discovery/command_detector.py` — Stage 3: Command fingerprint
- [x] `src/discovery/fingerprint_db.py` — Banner + prompt + command fingerprints
- [x] `src/discovery/vendor_cache.py` — Redis cache de vendors (com fallback local)
- [x] Testes unitários dos detectores (35 testes)
- [x] Testes de integração do pipeline completo
- [x] Fixtures: banners SSH (Huawei, Datacom)
- [x] Fixtures: prompts CLI (Huawei, Datacom)

### 1.5 Parsing Engine
- [x] `src/parsers/engine.py` — Dispatcher (TTP → TextFSM → raw)
- [x] `src/parsers/ttp_parser.py` — TTP wrapper
- [x] `src/parsers/textfsm_parser.py` — TextFSM wrapper
- [x] Testes do parsing engine (7 testes)

---

## Fase 2 — Driver Huawei (Primeiro Vendor)

> Objetivo: Implementar o driver Huawei completo com TDD para todos os parsers.

### 2.1 Estrutura do Driver
- [x] `src/drivers/base/base_driver.py` — Abstract BaseDriver (22 métodos abstratos)
- [x] `src/drivers/base/command_registry.py` — Command utilities
- [x] `src/drivers/base/models.py` — CommandResult, ConfigResult
- [x] `src/drivers/factory.py` — Driver Factory (com auto-detection)
- [x] `src/drivers/huawei/driver.py` — HuaweiDriver (completo)
- [x] `src/drivers/huawei/commands.py` — Command Map (33 comandos)
- [x] `src/drivers/huawei/parsers.py` — Parser Dispatcher
- [x] `src/drivers/huawei/capabilities.py` — Capabilities

### 2.2 Fixtures CLI (Captura de saídas reais)
- [x] `tests/fixtures/huawei/display_version.txt`
- [x] `tests/fixtures/huawei/display_interface_brief.txt`
- [x] `tests/fixtures/huawei/display_interface_brief_empty.txt`
- [x] `tests/fixtures/huawei/display_ip_interface_brief.txt`
- [x] `tests/fixtures/huawei/display_eth_trunk.txt`
- [x] `tests/fixtures/huawei/display_lacp_brief.txt`
- [x] `tests/fixtures/huawei/display_ospf_peer_brief.txt`
- [x] `tests/fixtures/huawei/display_bgp_peer.txt`
- [x] `tests/fixtures/huawei/display_ip_routing_table.txt`
- [x] `tests/fixtures/huawei/display_mpls_ldp_session.txt`
- [x] `tests/fixtures/huawei/display_mpls_lsp.txt`
- [x] `tests/fixtures/huawei/display_lldp_neighbor_brief.txt`
- [x] `tests/fixtures/huawei/display_arp.txt`
- [x] `tests/fixtures/huawei/display_mac_address.txt`
- [x] `tests/fixtures/huawei/display_vlan.txt`
- [x] `tests/fixtures/huawei/display_vsi.txt`
- [x] `tests/fixtures/huawei/display_mpls_l2vc_brief.txt`
- [x] `tests/fixtures/huawei/display_ip_vpn_instance.txt`

### 2.3 TTP Templates + Testes (TDD) — 16 templates, 19 testes
- [x] `device_info.ttp` + testes
- [x] `interfaces_brief.ttp` + testes
- [x] `ip_interfaces.ttp` + testes
- [x] `lag_summary.ttp` + testes
- [x] `ospf_neighbors.ttp` + testes
- [x] `bgp_peers.ttp` + testes
- [x] `routing_table.ttp` + testes
- [x] `mpls_ldp_session.ttp` + testes
- [x] `mpls_lsp.ttp` + testes
- [x] `lldp_neighbors.ttp` + testes
- [x] `arp_table.ttp` + testes
- [x] `mac_table.ttp` + testes
- [x] `vlan_table.ttp` + testes
- [x] `vpls_vsi.ttp` + testes
- [x] `vpws_l2vc_brief.ttp` + testes
- [x] `vpn_instances.ttp` + testes

### 2.4 Integração do Driver Huawei — 25 testes de integração
- [x] Teste de integração: SSH Engine + Huawei Driver (mock SSH)
- [x] Teste de integração: coleta completa de um device (14 métodos testados)
- [x] Validação de normalização dos dados (Pydantic models)
- [x] Teste da Driver Factory (registro, get_driver, UnsupportedVendorError)

---

## Fase 3 — Driver Datacom (Segundo Vendor)

> Objetivo: Implementar o driver Datacom seguindo o mesmo padrão do Huawei.

### 3.1 Estrutura do Driver
- [x] `src/drivers/datacom/driver.py` — DatacomDriver (completo, 22 métodos)
- [x] `src/drivers/datacom/commands.py` — Command Map (34 comandos)
- [x] `src/drivers/datacom/parsers.py` — Parser Dispatcher
- [x] `src/drivers/datacom/capabilities.py` — Capabilities (23 features)

### 3.2 Fixtures CLI — 17 arquivos
- [x] `tests/fixtures/datacom/show_inventory.txt`
- [x] `tests/fixtures/datacom/show_interface_link.txt`
- [x] `tests/fixtures/datacom/show_interface_link_empty.txt`
- [x] `tests/fixtures/datacom/show_interface_utilization.txt`
- [x] `tests/fixtures/datacom/show_link_aggregation_brief.txt`
- [x] `tests/fixtures/datacom/show_link_aggregation_interfaces.txt`
- [x] `tests/fixtures/datacom/show_ip_ospf_neighbor_brief.txt`
- [x] `tests/fixtures/datacom/show_ip_bgp_summary.txt`
- [x] `tests/fixtures/datacom/show_ip_route.txt`
- [x] `tests/fixtures/datacom/show_mpls_ldp_neighbor_brief.txt`
- [x] `tests/fixtures/datacom/show_mpls_ldp_database.txt`
- [x] `tests/fixtures/datacom/show_lldp_neighbor_brief.txt`
- [x] `tests/fixtures/datacom/show_ip_host_table_brief.txt`
- [x] `tests/fixtures/datacom/show_mac_address_table_brief.txt`
- [x] `tests/fixtures/datacom/show_mpls_l2vpn_vpls_brief.txt`
- [x] `tests/fixtures/datacom/show_mpls_l2vpn_vpws_brief.txt`
- [x] `tests/fixtures/datacom/show_vrf.txt`

### 3.3 TTP Templates + Testes (TDD) — 16 templates, 18 testes
- [x] `device_info.ttp` + testes
- [x] `interfaces_brief.ttp` + testes
- [x] `lag_summary.ttp` + testes
- [x] `lag_members.ttp` + testes
- [x] `ospf_neighbors.ttp` + testes
- [x] `bgp_summary.ttp` + testes
- [x] `routing_table.ttp` + testes
- [x] `mpls_ldp_neighbors.ttp` + testes
- [x] `mpls_ldp_database.ttp` + testes
- [x] `lldp_neighbors.ttp` + testes
- [x] `arp_table.ttp` + testes
- [x] `mac_table.ttp` + testes
- [x] `vpls_brief.ttp` + testes
- [x] `vpws_brief.ttp` + testes
- [x] `vpn_instances.ttp` + testes
- [x] `vlan_config.ttp`

### 3.4 Integração do Driver Datacom — 23 testes de integração
- [x] Teste de integração: SSH Engine + Datacom Driver (mock SSH)
- [x] Teste de integração: coleta completa de um device (14 métodos testados)
- [x] Validação de normalização: mesmo formato Pydantic que Huawei
- [x] Teste da Driver Factory (registro, get_driver para "datacom")

---

## Fase 4 — MCP Server e Tools ✅ COMPLETED

> Objetivo: Expor todas as funcionalidades via MCP protocol.
> **Status:** 27 tools implementadas, 24 testes de integração, 390 testes totais passando.

### 4.1 MCP Server ✅
- [x] `src/mcp_server/server.py` — FastMCP server setup (MCP SDK 1.26.0)
- [x] Configuração de transport (stdio / SSE / streamable-http)
- [x] Registro de tools via módulos separados (10 módulos de tools)
- [x] `src/mcp_server/dependencies.py` — Singleton SSHEngine, VendorResolver, Credentials
- [x] `src/mcp_server/tools/__init__.py` — Pacote de tools

### 4.2 Tools P0 (MVP — 27 tools) ✅
**Device Tools (3):**
- [x] `get_device_info` — Hostname, model, firmware, serial, uptime
- [x] `get_device_config` — Running configuration (com filtro por section)
- [x] `get_full_device_state` — Snapshot completo do dispositivo

**Interface Tools (3):**
- [x] `get_interfaces` — Lista de interfaces com status e IP
- [x] `get_interface_detail` — Detalhes de interface específica
- [x] `get_interface_counters` — Counters de tráfego

**LAG Tools (2):**
- [x] `get_lag_summary` — Resumo de todos os LAGs
- [x] `get_lag_members` — Membros de LAG específico

**Routing Tools (3):**
- [x] `get_ospf_neighbors` — Adjacências OSPF
- [x] `get_bgp_peers` — Peers BGP com prefixos e estado
- [x] `get_routing_table` — Tabela de rotas IP (com filtro VRF)

**MPLS Tools (2):**
- [x] `get_mpls_ldp_sessions` — Sessões LDP
- [x] `get_mpls_lsp` — Label Switched Paths

**L2 Tools (4):**
- [x] `get_lldp_neighbors` — Vizinhos LLDP
- [x] `get_mac_table` — Tabela MAC (com filtro VLAN)
- [x] `get_arp_table` — Tabela ARP (com filtro VRF)
- [x] `get_vlan_table` — Configuração de VLANs

**Service Tools (3):**
- [x] `get_vpls_services` — Serviços VPLS
- [x] `get_vpws_services` — Circuitos VPWS/VLL
- [x] `get_vpn_instances` — Instâncias VPN/VRF

**Command Tools (3):**
- [x] `run_command` — Comando CLI arbitrário
- [x] `run_commands` — Múltiplos comandos CLI
- [x] `backup_config` — Backup da configuração

**Diagnostic Tools (2):**
- [x] `ping` — ICMP ping via dispositivo
- [x] `traceroute` — Traceroute via dispositivo

**Discovery Tools (2):**
- [x] `detect_device_vendor` — Auto-detecção de vendor
- [x] `bulk_detect_vendors` — Detecção em lote

### 4.3 Testes de Integração MCP ✅ (24 testes)
- [x] Registro de 27 tools verificado
- [x] Descrições e input schemas validados
- [x] Parâmetro `device` obrigatório em todas as tools
- [x] Parâmetro `vendor` opcional em tools de dados
- [x] 11 testes de execução real com driver Huawei mockado
- [x] 3 testes de error handling (ConnectionError, UnsupportedVendorError, TimeoutError)
- [x] 5 testes de validação de parâmetros obrigatórios

---

## Fase 5 — Cache, Queue e Workers ✅ COMPLETED

> Objetivo: Adicionar infraestrutura para escalar.
> **Status:** Cache Layer + Task Queue + Workers implementados, 39 testes novos, 429 testes totais passando.

### 5.1 Cache Layer ✅
- [x] `src/cache/redis_client.py` — Pool Redis compartilhado (async, `REDIS_URL`)
- [x] `src/cache/command_cache.py` — Cache de comandos CLI (SHA256 key, TTL por tipo)
  - TTL configurável por tipo: `device_info` 1h, `interfaces` 1min, `routing_table` 2min, etc.
  - Métodos: `get`, `set`, `invalidate_device`, `invalidate_all`, `stats` (hits/misses)
- [x] `src/cache/state_cache.py` — Cache de estado completo do device (TTL 10min)
  - Métodos: `get`, `set`, `invalidate`, `list_cached_devices`, `get_ttl`
- [x] `src/cache/__init__.py` — Re-exports públicos
- [x] 16 testes (9 command cache + 7 state cache) com Redis real

### 5.2 Task Queue ✅
- [x] `src/core/task_models.py` — Task, TaskPriority (4 níveis), TaskStatus (6 estados)
  - Prioridades: CRITICAL (100), HIGH (75), NORMAL (50), LOW (25)
  - Score baseado em prioridade + idade da task
- [x] `src/core/task_queue.py` — Fila Redis com sorted set (`ZADD/ZPOPMIN`)
  - Métodos: `enqueue`, `dequeue`, `complete`, `fail`, `get_task`, `queue_size`
  - Dead Letter Queue (DLQ) automática após `max_retries`
  - Re-enqueue automático em falhas recuperáveis
- [x] `src/core/task_scheduler.py` — Scheduler com jobs periódicos
  - `ScheduledJob`: nome, tool, intervalo, prioridade
  - `TaskScheduler`: tick loop async, add/remove/list jobs
- [x] 16 testes (6 models + 10 queue) com Redis real

### 5.3 Workers ✅
- [x] `src/core/worker.py` — Worker process com UUID
  - Consome tasks via `TaskQueue.dequeue()`
  - Executa via `tool_handler` (compatível com `FastMCP.call_tool`)
  - Heartbeat a cada 5s (Redis key com TTL 15s)
  - Graceful shutdown via `stop()` + signal handlers (SIGTERM/SIGINT)
  - `get_active_workers()` para listar workers ativos
  - Stats: `tasks_processed`, `tasks_failed`, `current_task`
- [x] 7 testes (mocked: ID, stats, stop, process success/failure, run/stop)

---

## Fase 6 — Digital Twin Enrichment + Workflow Engine ✅ COMPLETED

> Objetivo: Enriquecer o modelo Digital Twin, adicionar tools avançadas e implementar Workflow Engine com tool chaining.

### 6.1 Enriquecimento dos Modelos ✅
- [x] `src/models/interface.py` — Adicionado `is_subinterface`, `parent_interface`, `in_utilization_percent`, `out_utilization_percent`; novo `InterfaceUtilization`
- [x] `src/models/bgp.py` — Adicionado `local_as`, `peer_group`, `hold_time`, `keepalive`, `md5_auth`, `messages_received`, `messages_sent`, `multihop_ttl`
- [x] `src/models/routing.py` — OSPFNeighbor enriquecido com `uptime`, `bfd_status`, `dr_address`, `bdr_address`
- [x] `src/models/lag.py` — LAGMember enriquecido com `lacp_priority`, `lacp_timeout`, `weight`
- [x] `src/models/inventory.py` — Novo modelo `Transceiver` (com potência TX/RX, temperatura, bias); DeviceInventory com `fans`, `power_supplies`, `transceivers`
- [x] `src/models/device.py` — DeviceStatus enriquecido com `alarm_count`, `alarm_severity`, `uptime`
- [x] `src/models/state.py` — DeviceState com `interface_utilization`, `inventory`

### 6.2 TTP Templates Novos ✅
- [x] `src/drivers/datacom/templates/inventory.ttp` — Parser para `show inventory` (chassis, modules, transceivers, fans, PSUs)
- [x] `src/drivers/datacom/templates/interface_utilization.ttp` — Parser para `show interface utilization`

### 6.3 Melhorias nos Drivers ✅
- [x] **DatacomDriver** — `get_full_device_state()` com `asyncio.gather()` (16 chamadas paralelas); `get_interface_utilization()` implementado; `get_device_inventory()` completo; `_parse_bps()` e `_build_interface_name()` helpers; hostname correto via `show running-config | include hostname`
- [x] **HuaweiDriver** — `get_full_device_state()` com `asyncio.gather()` (16 chamadas paralelas); detecção de subinterfaces (dot notation); parse de `in_utilization_percent`/`out_utilization_percent`

### 6.4 Novos Comandos ✅
- [x] `src/drivers/datacom/commands.py` — `device_hostname`, `inventory`, `alarms`, `mpls_ldp_database_all`
- [x] `src/drivers/huawei/commands.py` — `environment`, `alarms`, `inventory`

### 6.5 Novas MCP Tools ✅
**Inventory Tools (3):**
- [x] `get_device_inventory` — Hardware inventory (chassis, modules, fans, PSUs, transceivers)
- [x] `get_interface_utilization` — Utilização de interfaces em bps (Datacom)
- [x] `get_device_status` — CPU, memória, temperatura, alarmes

**Routing Tools (1 adicional):**
- [x] `get_bgp_routes` — Tabela de rotas BGP

**Topology Tools (1):**
- [x] `get_network_topology` — Mapa de topologia física via LLDP (múltiplos devices em paralelo, deduplicação de links bidirecionais)

### 6.6 Workflow Engine ✅
- [x] `src/core/workflow_engine.py` — WorkflowEngine com `WorkflowResult` e `StepResult`
  - `run_lag_diagnostics()` — Step 1: coleta LAGs → Step 2: identifica degradados → Step 3: counters em paralelo
  - `run_bgp_health_check()` — Step 1: peers → Step 2: não-Established → Step 3: ping para cada down peer
  - `run_interface_diagnostics()` — Steps 1-4 em paralelo (detail + counters + LLDP + OSPF)
  - Sessão SSH única compartilhada entre todos os steps

**Workflow MCP Tools (3):**
- [x] `lag_diagnostics` — Diagnóstico multi-step de LAGs
- [x] `bgp_health_check` — Health check multi-step de BGP com ping opcional
- [x] `interface_diagnostics` — Diagnóstico multi-step de interface (4 coletas paralelas)

### 6.7 Config Tools (adiado — sem equipamento de teste)
- [ ] `configure_interface`
- [ ] `configure_vlan`
- [ ] `configure_lag`
- [ ] `configure_ospf`
- [ ] `configure_bgp_neighbor`
- [ ] `apply_config` (raw commands)
- [ ] Jinja2 config templates (Huawei + Datacom)

---

## Fase 7 — Produção

> Objetivo: Preparar para produção.

### 7.1 Produção
- [ ] Docker image otimizado (multi-stage, minimal)
- [ ] Health checks no Docker Compose
- [ ] Documentação de deploy
- [ ] Backup/restore de estado
- [ ] Rate limiting de proteção

---

## Fase 8 — Evolução Futura

> Funcionalidades pós-lançamento.

- [ ] Suporte a novos vendors (Cisco, Juniper, Nokia)


---

## Resumo de Progresso

| Fase | Status | Descrição |
|------|--------|-----------|
| **Fase 0** | ✅ Concluída | Fundação e Arquitetura |
| **Fase 1** | ✅ Concluída | Infraestrutura Core (281 testes) |
| **Fase 2** | ✅ Concluída | Driver Huawei (44 testes) |
| **Fase 3** | ✅ Concluída | Driver Datacom (41 testes) |
| **Fase 4** | ✅ Concluída | MCP Server e 27 Tools (24 testes) |
| **Fase 5** | ✅ Concluída | Cache, Queue e Workers (39 testes) |
| **Fase 6** | ✅ Concluída | Digital Twin Enrichment + Workflow Engine (38 tools, 3 workflows) |
| **Fase 7** | ⬜ Não iniciada | Produção |
| **Fase 8** | ⬜ Não iniciada | Evolução Futura |

**Legenda:** ✅ Concluída | 🟡 Em progresso | ⬜ Não iniciada
