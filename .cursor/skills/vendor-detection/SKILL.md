---
name: vendor-detection
description: Implement or extend the Vendor Auto-Detection system. Use when adding new vendor fingerprints, modifying the detection pipeline, or debugging vendor detection issues.
---

# Vendor Auto-Detection Implementation

## Contexto

O sistema detecta automaticamente o vendor de dispositivos de rede quando o parâmetro `vendor` não é fornecido na MCP tool call. A detecção usa uma pipeline de 4 estágios com fallback progressivo.

## Arquitetura

Duas camadas SSH separadas:
- **Discovery Layer**: socket puro + AsyncSSH (detectar vendor sem driver)
- **Automation Layer**: Scrapli (executar comandos com driver correto)

## Quando Usar Esta Skill

- Adicionar fingerprint de novo vendor
- Criar ou modificar detector (banner, prompt, command)
- Ajustar cache de vendors
- Debugar falhas de detecção
- Adicionar novo estágio de detecção

## Passos para Adicionar Novo Vendor à Detecção

### 1. Adicionar Banner Fingerprints

Editar `src/discovery/fingerprint_db.py`:

```python
BANNER_FINGERPRINTS: list[tuple[str, str]] = [
    # ... existentes ...
    ("NOVO_VENDOR_BANNER", "novo_vendor"),
]
```

### 2. Adicionar Prompt Fingerprints

```python
PROMPT_FINGERPRINTS: list[tuple[re.Pattern, str]] = [
    # ... existentes ...
    (re.compile(r"novo_prompt_pattern", re.MULTILINE), "novo_vendor"),
]
```

### 3. Adicionar Command Probes

```python
VENDOR_PROBE_COMMANDS: list[tuple[str, str, str]] = [
    # ... existentes ...
    ("show version", "NovoVendor", "novo_vendor"),
]
```

### 4. Registrar no Driver Registry

Editar `src/drivers/factory.py`:

```python
DRIVER_REGISTRY["novo_vendor"] = NovoVendorDriver
```

### 5. Adicionar Testes

Criar `tests/unit/test_discovery/`:

```python
def test_banner_detection_novo_vendor():
    banner = "SSH-2.0-NovoVendorSSH"
    assert match_banner(banner) == "novo_vendor"

def test_prompt_detection_novo_vendor():
    output = "hostname> "
    assert match_prompt(output) == "novo_vendor"

async def test_vendor_resolver_novo_vendor():
    vendor = await resolver.resolve("10.0.0.1")
    assert vendor == "novo_vendor"
```

### 6. Adicionar Fixture de Banner

Criar `tests/fixtures/discovery/banners/novo_vendor.txt`:

```
SSH-2.0-NovoVendorSSH_5.0
```

## Regras de Implementação

1. **Socket primeiro** — Banner detection SEMPRE antes de login
2. **Async obrigatório** — Todos os métodos são `async def`
3. **Cache sempre** — Resultado salvo em Redis (TTL 24h)
4. **Timeout curto** — Socket: 3s, Login: 10s, Command: 5s por probe
5. **Sem exceptions no caller** — Retornar `"unknown"` se todos os stages falharem
6. **Fingerprints case-insensitive** — Comparação sempre `upper()` ou `lower()`
7. **Testes TDD** — Escrever testes antes de adicionar fingerprints

## Estrutura de Arquivos

```
src/discovery/
├── __init__.py
├── vendor_resolver.py       # resolve_vendor() — orquestrador
├── banner_detector.py       # detect_vendor_by_banner() — socket TCP
├── prompt_detector.py       # detect_vendor_by_prompt() — AsyncSSH
├── command_detector.py      # detect_vendor_by_command() — AsyncSSH + cmd
├── fingerprint_db.py        # BANNER_FINGERPRINTS, PROMPT_FINGERPRINTS, etc.
└── vendor_cache.py          # VendorCache (Redis)

tests/unit/test_discovery/
├── test_banner_detector.py
├── test_prompt_detector.py
├── test_command_detector.py
├── test_vendor_resolver.py
└── test_fingerprint_db.py

tests/fixtures/discovery/
├── banners/
│   ├── huawei.txt
│   └── datacom.txt
└── prompts/
    ├── huawei.txt
    └── datacom.txt
```

## Performance Targets

| Operação | Tempo Máximo |
|----------|-------------|
| Cache hit | < 1ms |
| Banner detection (1 device) | < 200ms |
| Banner detection (1000 devices) | < 3s |
| Full pipeline (1 device) | < 10s |
| Bulk detection (1000 devices) | < 30s |
