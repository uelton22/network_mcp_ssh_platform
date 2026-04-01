# ADR-006: Vendor Auto-Detection Strategy

**Status:** Accepted
**Date:** 2026-03-06
**Deciders:** Architecture Team

---

## Context

Quando um usuário chama uma MCP tool (ex: `get_interfaces(device="10.0.0.1")`), o sistema precisa saber qual vendor driver usar. O parâmetro `vendor` pode não ser fornecido pelo usuário.

Bibliotecas como **Scrapli requerem o driver antes da conexão SSH**, impossibilitando usar Scrapli para a fase de discovery. Isso cria a necessidade de uma camada SSH separada exclusiva para detecção de vendor.

### Problema Central

```
MCP Tool Call → vendor=None → qual driver usar?
```

---

## Decision

**Implementar um Vendor Discovery Engine com pipeline de 4 estágios e duas camadas SSH separadas.**

### Duas Camadas SSH

| Camada | Biblioteca | Propósito | Requer Driver? |
|--------|-----------|-----------|----------------|
| **Discovery Layer** | Socket puro (asyncio) + AsyncSSH | Detectar vendor sem driver | Não |
| **Automation Layer** | Scrapli (async) | Executar comandos com driver | Sim |

### Pipeline de Detecção (4 Estágios — Fallback Progressivo)

1. **Stage 0 — Cache/Inventory** (~0ms): Verificar se o vendor já é conhecido via Redis cache ou inventário
2. **Stage 1 — SSH Banner via Socket** (~50-200ms): Abrir socket TCP na porta 22, ler banner SSH, analisar fingerprint (sem autenticação)
3. **Stage 2 — SSH Login + Prompt Analysis** (~1-3s): Login genérico via AsyncSSH, analisar padrão do prompt
4. **Stage 3 — Command Fingerprint** (~3-5s): Executar comandos de teste (`display version`, `show version`), analisar output

### Prioridade: Socket Primeiro

O Stage 1 (Socket/Banner) é **sempre executado primeiro** por ser:
- **Mais rápido** (~50-200ms vs 1-3s)
- **Sem autenticação** (não precisa de credenciais)
- **Sem risco** (não faz login no dispositivo)
- **Eficaz** (~80% de taxa de sucesso para dispositivos de rede)

---

## Alternatives Considered

### 1. Vendor Sempre Obrigatório
- **Prós:** Simplifica a arquitetura
- **Contras:** Péssima UX; requer que o usuário saiba o vendor de cada IP; inviável para bulk operations

### 2. Scrapli com Tentativa de Múltiplos Drivers
- **Prós:** Uma única biblioteca SSH
- **Contras:** Lento (conexão + falha + reconexão por vendor); desperdiça sessões SSH; Scrapli requer driver no construtor

### 3. SNMP para Detecção
- **Prós:** Padrão da indústria; sysDescr é vendor-agnostic
- **Contras:** SNMP nem sempre habilitado; requer community string; mais uma dependência; mais lento que banner SSH

### 4. Netconf Hello
- **Prós:** Resposta XML padronizada com capabilities
- **Contras:** Netconf nem sempre habilitado; Datacom tem suporte parcial; overhead de XML

---

## Consequences

### Positivas
- **UX superior:** Usuário não precisa saber o vendor do dispositivo
- **Bulk discovery ultra-rápido:** 1000 banners em ~3 segundos com asyncio
- **Cache inteligente:** Detecção roda apenas uma vez por dispositivo
- **Fallback robusto:** 4 níveis de detecção = ~99% de taxa de sucesso
- **Sem overhead em operações normais:** Cache hit = 0ms adicional
- **Compatível com inventário:** Se o vendor está no inventário, skip total da detecção

### Negativas
- **Duas bibliotecas SSH:** AsyncSSH para discovery + Scrapli para automação (complexidade adicional)
- **Dependência de banner:** Nem todos os vendors enviam banner identificável
- **Manutenção de fingerprints:** Precisa manter base de fingerprints atualizada

### Mitigações
- AsyncSSH é leve e usado apenas para discovery (não é core)
- Fingerprint database é extensível e versionada
- Cache elimina custo recorrente
- Stage 3 (command fingerprint) cobre os ~20% que o banner não identifica

---

## Technical Details

### Módulo Structure

```
src/discovery/
├── __init__.py
├── vendor_resolver.py       # Orquestrador principal
├── banner_detector.py       # Stage 1: Socket banner
├── prompt_detector.py       # Stage 2: AsyncSSH prompt
├── command_detector.py      # Stage 3: Command fingerprint
├── fingerprint_db.py        # Base de fingerprints
└── vendor_cache.py          # Redis cache
```

### Dependências Adicionais
- `asyncssh` — Apenas para stages 2-3 do discovery (login genérico)
- Nenhuma dependência adicional para Stage 1 (socket puro via `asyncio`)

### Redis Cache Schema
- **Key:** `vendor:{device_ip_or_hostname}`
- **Value:** vendor string (ex: `"huawei"`, `"datacom"`)
- **TTL:** 86400s (24 horas, configurável)

---

## References

- [Vendor Discovery Architecture](../architecture/vendor-discovery.md)
- [SSH Engine Architecture](../architecture/ssh-engine.md)
- [Vendor Drivers Architecture](../architecture/vendor-drivers.md)
- RFC 4253 — SSH Transport Layer Protocol (banner format)
