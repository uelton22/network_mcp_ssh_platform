---
name: docker-operations
description: Run project commands inside Docker containers. Use when running tests, linting, shell access, or any project command, since the project runs exclusively in Docker.
---

# Docker Operations

O projeto roda exclusivamente em Docker. Todo comando deve ser executado dentro do container.

## Comandos Frequentes

### Iniciar/Parar
```bash
docker compose up -d              # Iniciar
docker compose down               # Parar
docker compose up -d --build      # Rebuild + iniciar
```

### Testes
```bash
docker compose run --rm app pytest -v
docker compose run --rm app pytest --cov=src --cov-report=term-missing
docker compose run --rm app pytest tests/unit/test_parsers/ -v
docker compose run --rm app pytest -k "test_display_interface_brief"
```

### Qualidade
```bash
docker compose run --rm app ruff check src/
docker compose run --rm app ruff check src/ --fix
docker compose run --rm app ruff format src/
docker compose run --rm app mypy src/
```

### Debug
```bash
docker compose exec app bash          # Shell bash
docker compose exec app python        # Python REPL
docker compose logs -f app            # Logs
docker compose logs -f redis          # Logs Redis
```

### Desenvolvimento
```bash
# Hot-reload mode
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d
```

## Regra Principal
Nunca instalar dependências localmente. Nunca rodar `python` ou `pytest` diretamente. Sempre usar `docker compose run --rm app <comando>` ou `docker compose exec app <comando>`.

## Quando Rebuild é Necessário
- Mudança no `Dockerfile`
- Mudança no `pyproject.toml` (novas dependências)
- Usar: `docker compose build --no-cache`
