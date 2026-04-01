# Docker Setup — Network Digital Twin Platform

> Version: 1.0.0
> Last Updated: 2026-03-05

---

## 1. Princípio

O projeto roda **exclusivamente em Docker**. Nenhuma dependência precisa ser instalada localmente além de Docker e Docker Compose.

---

## 2. Arquitetura de Containers

```
┌─────────────────────────────────────────────┐
│              Docker Compose                  │
│                                              │
│  ┌─────────────────────┐  ┌──────────────┐  │
│  │       app            │  │    redis     │  │
│  │                      │  │              │  │
│  │  Python 3.12-slim    │  │  Redis 7     │  │
│  │  MCP Server          │  │  Alpine      │  │
│  │  Workers             │  │              │  │
│  │  SSH Engine          │  │  Cache       │  │
│  │                      │  │  Task Queue  │  │
│  └──────────┬───────────┘  └──────┬───────┘  │
│             │      platform-net    │          │
│             └──────────────────────┘          │
└─────────────────────────────────────────────┘
              │
              │ SSH (porta 22)
              ▼
        Network Devices
```

---

## 3. Serviços

| Serviço | Imagem | Porta | Função |
|---------|--------|-------|--------|
| `app` | Build local (Python 3.12-slim) | — | MCP Server, Workers, SSH Engine |
| `redis` | `redis:7-alpine` | 6379 | Cache de comandos, Task Queue |

---

## 4. Dockerfile (Multi-stage)

O Dockerfile usa multi-stage build para otimizar o tamanho da imagem:

- **Stage 1 (builder):** Instala dependências Python com compilação C
- **Stage 2 (runtime):** Imagem mínima com apenas o runtime necessário

Pacotes do sistema incluídos no runtime:
- `openssh-client` — necessário para Scrapli SSH
- `iputils-ping` — para diagnósticos

---

## 5. Comandos do Dia a Dia

### Iniciar

```bash
# Primeira vez (build + start)
docker compose up -d --build

# Próximas vezes
docker compose up -d
```

### Parar

```bash
docker compose down          # Para containers
docker compose down -v       # Para + remove volumes (limpa Redis)
```

### Desenvolvimento

```bash
# Dev mode com hot-reload (monta src/ como volume)
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d
```

### Testes

```bash
# Executar todos os testes
docker compose run --rm app pytest -v

# Testes com cobertura
docker compose run --rm app pytest --cov=src --cov-report=term-missing

# Testes de parser específico
docker compose run --rm app pytest tests/unit/test_parsers/test_huawei_parsers.py -v

# Testes de um comando específico
docker compose run --rm app pytest -k "test_display_interface_brief" -v
```

### Qualidade de Código

```bash
# Lint
docker compose run --rm app ruff check src/

# Auto-fix lint
docker compose run --rm app ruff check src/ --fix

# Format
docker compose run --rm app ruff format src/

# Type check
docker compose run --rm app mypy src/
```

### Debug e Shell

```bash
# Acessar bash do container
docker compose exec app bash

# Python shell interativo
docker compose exec app python

# Ver logs
docker compose logs -f app
docker compose logs -f redis

# Inspecionar container
docker compose exec app env        # Variáveis de ambiente
docker compose exec app pip list   # Dependências instaladas
```

### Rebuild

```bash
# Rebuild sem cache (após mudar Dockerfile ou dependências)
docker compose build --no-cache

# Rebuild e reiniciar
docker compose up -d --build
```

---

## 6. Variáveis de Ambiente

Todas as configurações são via variáveis de ambiente (`.env`):

```bash
cp .env.example .env
# Edite .env com suas configurações
```

As variáveis são carregadas automaticamente pelo Docker Compose via `env_file: .env`.

---

## 7. Volumes

| Volume | Tipo | Propósito |
|--------|------|-----------|
| `redis-data` | Named volume | Persistência do Redis entre restarts |
| `./src:/app/src` | Bind mount (dev) | Hot-reload do código |
| `./tests:/app/tests` | Bind mount (dev) | Atualização de testes sem rebuild |

---

## 8. Rede

Todos os containers compartilham a rede `platform-net` (bridge).

O container `app` acessa a rede externa para SSH nos dispositivos. O Redis é acessível apenas internamente na rede Docker.

---

## 9. Produção

Para produção, ajustar:

```yaml
services:
  app:
    restart: always
    deploy:
      resources:
        limits:
          memory: 2G
          cpus: '2'
    healthcheck:
      test: ["CMD", "python", "-c", "import sys; sys.exit(0)"]
      interval: 30s
      timeout: 10s
      retries: 3
```

Para escalar workers:

```bash
docker compose up -d --scale app=3
```

---

## 10. Troubleshooting

| Problema | Solução |
|----------|---------|
| Container não inicia | `docker compose logs app` para ver erros |
| Redis não conecta | Verificar se o Redis está healthy: `docker compose ps` |
| SSH falha para devices | Verificar que o container tem acesso à rede dos devices |
| Testes falham | `docker compose run --rm app pytest -v --tb=long` |
| Dependência faltando | `docker compose build --no-cache` |
| Porta 6379 em uso | Parar Redis local ou mudar porta no compose |
