# Network Digital Twin Platform

**Plataforma enterprise de automação de rede e Digital Twin para ambientes ISP/Telecom.**

Conecte-se a milhares de dispositivos de rede, extraia dados estruturados, construa um modelo normalizado da rede e automatize configurações com segurança — tudo exposto via MCP (Model Context Protocol) para integração com IA, scripts e sistemas externos.

---

## Visão Geral

```
                 ┌─────────────────────────────────────┐
                 │              CLIENTES                │
                 │                                      │
                 │   AI Chat  │  Python  │  Go  │  CLI  │
                 │   LangGraph │ OpenClaw │ REST │ Cron  │
                 └──────────────────┬───────────────────┘
                                    │ MCP Protocol
                 ┌──────────────────▼───────────────────┐
                 │           MCP SERVER                  │
                 │       77 Tools │ Resources            │
                 └──────────────────┬───────────────────┘
                                    │
                 ┌──────────────────▼───────────────────┐
                 │         WORKFLOW ENGINE               │
                 │     Orquestração multi-step           │
                 └──────────────────┬───────────────────┘
                                    │
                 ┌──────────────────▼───────────────────┐
                 │           TASK QUEUE                  │
                 │        Redis + Scheduler              │
                 └──────────────────┬───────────────────┘
                                    │
              ┌─────────────────────┼─────────────────────┐
              │                     │                     │
       ┌──────▼──────┐      ┌──────▼──────┐       ┌──────▼──────┐
       │  Worker #1  │      │  Worker #2  │       │  Worker #N  │
       │  SSH Engine │      │  SSH Engine │       │  SSH Engine │
       └──────┬──────┘      └──────┬──────┘       └──────┬──────┘
              │                     │                     │
              └─────────────────────┼─────────────────────┘
                                    │
                         ┌──────────▼──────────┐
                         │   DEVICE DRIVERS    │
                         │  Huawei │ Datacom   │
                         └──────────┬──────────┘
                                    │
                              SSH / CLI
                                    │
                         ┌──────────▼──────────┐
                         │  NETWORK DEVICES    │
                         │  1000+ dispositivos │
                         └─────────────────────┘
```

---

## Funcionalidades Principais

| Funcionalidade | Descrição |
|----------------|-----------|
| **Multi-Vendor** | Suporte a Huawei VRP e Datacom DmOS com arquitetura extensível para novos vendors |
| **Vendor Auto-Detection** | Detecção automática de vendor via SSH banner (socket), prompt e command fingerprint — vendor é opcional em todas as tools |
| **SSH Engine** | Engine distribuído com connection pool, rate limiting, retry automático e anti-lock CLI |
| **79 MCP Tools** | Tools atômicas para coleta de dados, configuração, diagnóstico e vendor discovery |
| **Digital Twin** | Modelo normalizado vendor-agnostic de toda a rede (dispositivos, interfaces, protocolos, serviços, topologia) |
| **Parsing TTP** | Templates TTP para converter CLI text → JSON estruturado com TDD |
| **Workflows** | Orquestração de operações multi-step (LAG diagnostics, BGP health, etc.) |
| **Configuração Segura** | Automação de config com templates Jinja2, dry-run e rollback |
| **Cache Inteligente** | Cache de comandos com TTL no Redis para reduzir chamadas SSH |
| **Execução Paralela** | asyncio + workers distribuídos para operar em 1000+ dispositivos |
| **Observabilidade** | Logs estruturados, métricas Prometheus, tracing OpenTelemetry |

---

## Vendors Suportados

| Vendor | Plataforma | CLI | Config Mode | Pager Disable | Parsing |
|--------|-----------|-----|-------------|---------------|---------|
| **Huawei** | VRP (S5700, S6720, etc.) | `display` | `system-view` → `save` | `screen-length 0 temporary` | TTP |
| **Datacom** | DmOS (DM4610, DM4270, etc.) | `show` | `config terminal` → `commit` | `paginate false` | TTP |

---

## Dados Coletados

A plataforma coleta e normaliza os seguintes dados de cada dispositivo:

- **Device** — hostname, modelo, firmware, serial, CPU, memória
- **Interfaces** — status, velocidade, contadores, utilização
- **LAG** — Eth-Trunk/LAG com membros e status LACP
- **OSPF** — vizinhos, áreas, interfaces, LSDB
- **BGP** — peers, rotas recebidas/anunciadas, VPNv4
- **MPLS/LDP** — sessões LDP, LSPs, interfaces MPLS
- **VPLS** — serviços VSI, PWs, bridge-domains
- **VPWS** — circuitos L2, pseudowires
- **L3VPN** — VRFs, route-distinguisher, route-targets
- **LLDP** — vizinhos, topologia descoberta
- **Routing** — tabela de rotas IPv4/IPv6 por protocolo
- **ARP/MAC** — tabela ARP/host-table e MAC address
- **VLANs** — configuração de VLANs e associações

---

## Tech Stack

| Componente | Tecnologia |
|-----------|-----------|
| Linguagem | Python 3.12+ |
| SSH | Scrapli (async) |
| Parsing | TTP (primário), TextFSM (fallback) |
| Config Templates | Jinja2 |
| Modelos de Dados | Pydantic v2 |
| Cache / Queue | Redis |
| Protocolo | MCP (Model Context Protocol) |
| Observabilidade | structlog + Prometheus |
| Testes | pytest + pytest-asyncio |
| Containers | Docker + Docker Compose |
| Linting | Ruff |
| Type Check | mypy |

---

## Pré-requisitos

- **Docker** e **Docker Compose** instalados
- Acesso SSH aos dispositivos de rede
- (Opcional) Redis externo para produção

---

## Quick Start

### 1. Clone o repositório

```bash
git clone <repo-url>
cd network-mcp-platform
```

### 2. Configure as variáveis de ambiente

```bash
cp .env.example .env
# Edite .env com suas configurações
```

### 3. Inicie com Docker Compose

```bash
# Ambiente de desenvolvimento completo (app + redis)
docker compose up -d

# Ver logs
docker compose logs -f app

# Executar testes
docker compose run --rm app pytest

# Acessar shell do container
docker compose exec app bash
```

### 4. Modo desenvolvimento (com hot-reload)

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d
```

---

## Estrutura do Projeto

```
network-mcp-platform/
│
├── src/
│   ├── mcp_server/              # MCP Server e Tools
│   │   ├── server.py            # Entry point do MCP server
│   │   └── tools/               # 77 MCP tools organizadas por categoria
│   │       ├── device_tools.py
│   │       ├── interface_tools.py
│   │       ├── routing_tools.py
│   │       ├── mpls_tools.py
│   │       ├── service_tools.py
│   │       ├── lldp_tools.py
│   │       ├── config_tools.py
│   │       └── diagnostic_tools.py
│   │
│   ├── core/                    # Lógica de negócio
│   │   ├── workflow_engine.py
│   │   ├── task_scheduler.py
│   │   └── worker.py
│   │
│   ├── ssh_engine/              # Engine SSH distribuído
│   │   ├── connection/          # Pool e gerenciamento de conexões
│   │   ├── session/             # Inicialização e monitoramento
│   │   ├── command/             # Execução, retry e timeout
│   │   ├── cli/                 # Prompts, pager, anti-lock
│   │   └── output/              # Limpeza e streaming
│   │
│   ├── drivers/                 # Drivers vendor-specific
│   │   ├── base/                # BaseDriver abstrato
│   │   ├── huawei/              # Driver Huawei VRP
│   │   │   ├── driver.py
│   │   │   ├── commands.py
│   │   │   ├── parsers.py
│   │   │   └── templates/       # TTP templates
│   │   └── datacom/             # Driver Datacom DmOS
│   │       ├── driver.py
│   │       ├── commands.py
│   │       ├── parsers.py
│   │       └── templates/       # TTP templates
│   │
│   ├── parsers/                 # Engine de parsing (TTP/TextFSM)
│   ├── models/                  # Modelos Pydantic (Digital Twin)
│   ├── cache/                   # Camada de cache (Redis)
│   └── observability/           # Logs, métricas, tracing
│
├── tests/
│   ├── fixtures/                # Saídas CLI reais para TDD
│   │   ├── huawei/              # display_interface_brief.txt, etc.
│   │   └── datacom/             # show_interface_link.txt, etc.
│   ├── unit/                    # Testes unitários
│   └── integration/             # Testes de integração
│
├── docs/                        # Documentação completa
│   ├── architecture/            # Arquitetura do sistema
│   ├── adr/                     # Architecture Decision Records
│   ├── network-model/           # Digital Twin Model
│   ├── drivers/                 # Knowledge base dos vendors
│   └── guidelines/              # Guias de desenvolvimento
│
├── .cursor/
│   ├── rules/                   # 15 Cursor rules (.mdc)
│   └── skills/                  # 9 Cursor skills (SKILL.md)
│
├── Dockerfile                   # Container da aplicação
├── docker-compose.yml           # Stack completa (app + redis)
├── docker-compose.dev.yml       # Override para desenvolvimento
├── pyproject.toml               # Dependências e config
├── .env.example                 # Variáveis de ambiente
├── PHASES.md                    # Fases do projeto com tracking
└── README.md                    # Este arquivo
```

---

## Docker

O projeto roda **exclusivamente em Docker**. Não é necessário instalar Python, Redis ou qualquer dependência localmente.

### Comandos Essenciais

```bash
# Iniciar tudo
docker compose up -d

# Parar tudo
docker compose down

# Rebuild após mudanças no Dockerfile
docker compose build

# Executar testes
docker compose run --rm app pytest -v

# Executar testes com cobertura
docker compose run --rm app pytest --cov=src --cov-report=term-missing

# Executar linting
docker compose run --rm app ruff check src/

# Executar type checking
docker compose run --rm app mypy src/

# Acessar shell Python no container
docker compose exec app python

# Acessar bash no container
docker compose exec app bash

# Ver logs em tempo real
docker compose logs -f app
```

### Serviços Docker Compose

| Serviço | Porta | Descrição |
|---------|-------|-----------|
| `app` | - | MCP Server + Workers |
| `redis` | 6379 | Cache + Task Queue |

---

## MCP Tools (Exemplos)

### Vendor Auto-Detection

```python
# Vendor é SEMPRE opcional — auto-detectado se não fornecido
result = await mcp.call_tool("get_interfaces", device="10.0.0.1")             # auto-detect
result = await mcp.call_tool("get_interfaces", device="10.0.0.1", vendor="huawei")  # explícito

# Detectar vendor de um ou mais dispositivos
result = await mcp.call_tool("detect_device_vendor", device="10.0.0.1")
result = await mcp.call_tool("bulk_detect_vendors", devices=["10.0.0.1", "10.0.0.2", "10.0.0.3"])
```

### Coleta de dados

```python
# Via MCP client — vendor é auto-detectado
result = await mcp.call_tool("get_interfaces", device="core-router-01")
result = await mcp.call_tool("get_ospf_neighbors", device="pe-router-01")
result = await mcp.call_tool("get_bgp_peers", device="border-01")
result = await mcp.call_tool("get_lldp_neighbors", device="sw-access-01")
result = await mcp.call_tool("get_vpls_services", device="pe-router-01")
```

### Configuração

```python
result = await mcp.call_tool("configure_interface",
    device="core-01",
    interface="GigabitEthernet0/0/1",
    description="UPLINK-PE01",
    mtu=9216
)
```

### Diagnóstico

```python
result = await mcp.call_tool("ping",
    device="core-01",
    destination="10.0.0.1",
    count=5
)
```

### Workflow de alto nível

```python
result = await mcp.call_tool("lag_diagnostics",
    device="core-01",
    lag_id="Eth-Trunk1"
)
```

---

## Documentação

| Documento | Descrição |
|-----------|-----------|
| [System Architecture](docs/architecture/system-architecture.md) | Arquitetura completa com 11 componentes |
| [Vendor Discovery](docs/architecture/vendor-discovery.md) | Auto-detecção de vendor (socket, prompt, fingerprint) |
| [SSH Engine](docs/architecture/ssh-engine.md) | Engine SSH com pool, retry, anti-lock |
| [Vendor Drivers](docs/architecture/vendor-drivers.md) | Driver Pattern e command maps |
| [MCP Tools](docs/architecture/mcp-tools.md) | Catálogo de 79 MCP tools |
| [Digital Twin Model](docs/network-model/digital-twin-model.md) | 15+ modelos Pydantic normalizados |
| [TDD Strategy](docs/architecture/tdd-strategy.md) | Estratégia TDD com TTP templates |
| [Docker Setup](docs/architecture/docker-setup.md) | Configuração Docker e ambientes |
| [Development Guidelines](docs/guidelines/development-guidelines.md) | Padrões de código e convenções |
| [Huawei Knowledge Base](docs/drivers/huawei-knowledge-base.md) | ~70 comandos Huawei mapeados |
| [Datacom Knowledge Base](docs/drivers/datacom-knowledge-base.md) | ~60 comandos Datacom mapeados |
| [ADR-001: Driver Architecture](docs/adr/ADR-001-driver-architecture.md) | Decisão: Driver Pattern |
| [ADR-002: SSH Engine](docs/adr/ADR-002-ssh-engine-design.md) | Decisão: Scrapli async |
| [ADR-003: Digital Twin](docs/adr/ADR-003-digital-twin-model.md) | Decisão: Pydantic models |
| [ADR-004: Parsing](docs/adr/ADR-004-parsing-strategy.md) | Decisão: TTP primário |
| [ADR-005: Task Queue](docs/adr/ADR-005-task-queue-architecture.md) | Decisão: Redis async |
| [ADR-006: Vendor Detection](docs/adr/ADR-006-vendor-auto-detection.md) | Decisão: Socket-first auto-detection |
| [Fases do Projeto](PHASES.md) | Roadmap com tracking de progresso |

---

## Cursor AI Integration

O projeto inclui **16 rules** e **10 skills** para o Cursor AI, garantindo que toda contribuição siga os padrões da plataforma:

### Rules (`.cursor/rules/`)
- `project-overview` — Contexto geral do projeto
- `vendor-abstraction` — Isolamento de vendor
- `command-isolation` — Comandos nos command maps
- `parsing-strategy` — TTP primeiro, sem JSON Datacom
- `async-patterns` — Async obrigatório
- `mcp-tools` — Tools stateless e atômicas
- `data-models` — Pydantic v2 para tudo
- `tdd-parsers` — TDD para parsers
- `error-handling` — Erros tipados
- `project-structure` — Dependências entre módulos
- `config-safety` — Segurança em configurações
- `naming-conventions` — Padrões de nomes
- `ssh-engine` — Pool, rate limit, retry
- `huawei-driver` — Especificidades Huawei VRP
- `datacom-driver` — Especificidades Datacom DmOS
- `vendor-detection` — Auto-detecção de vendor (socket-first)
- `docker-environment` — Docker como ambiente padrão

### Skills (`.cursor/skills/`)
- `create-vendor-driver` — Criar driver para novo vendor
- `create-ttp-parser` — Criar template TTP
- `add-mcp-tool` — Adicionar MCP tool
- `add-driver-command` — Adicionar comando a driver existente
- `create-workflow` — Criar workflow multi-step
- `extend-digital-twin` — Estender modelo de dados
- `create-config-template` — Criar template Jinja2
- `add-test-fixtures` — Adicionar fixtures de teste
- `debug-parser` — Debugar parsing TTP
- `vendor-detection` — Implementar/estender auto-detecção de vendor

---

## Escalabilidade

| Cenário | Dispositivos | Workers | Infraestrutura |
|---------|-------------|---------|----------------|
| **Dev/Teste** | ~50 | 1 (in-process) | Docker Compose local |
| **ISP Pequeno** | ~200 | 2-3 | Docker Compose em servidor |
| **ISP Médio** | ~500 | 5 | Docker Swarm / K8s |
| **ISP Grande** | 1000+ | 10+ | Kubernetes cluster |

---

## Comparação com o Mercado

Esta plataforma combina funcionalidades de:

| Produto | O que pegamos |
|---------|--------------|
| **Cisco NSO** | Abstração multi-vendor, modelo de dados normalizado |
| **Juniper Apstra** | Intent-based, Digital Twin |
| **Forward Networks** | Representação digital da rede |
| **Nornir** | Execução paralela, inventário |
| **Netbox** | Modelo de dados de rede |

---

## Licença

Projeto proprietário. Todos os direitos reservados.
