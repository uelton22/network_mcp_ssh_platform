# Vendor Auto-Detection Architecture

> Version: 1.0.0
> Status: Draft
> Last Updated: 2026-03-06

---

## 1. Problema

Quando um usuário chama uma MCP tool (ex: `get_interfaces(device="10.0.0.1")`), o sistema precisa saber qual vendor driver usar (Huawei, Datacom, etc.). Se o campo `vendor` não for fornecido, o sistema deve **detectar automaticamente** o vendor do dispositivo.

Bibliotecas como Scrapli **requerem o driver antes da conexão** — logo, não servem para a fase de discovery. Isso exige uma **camada SSH separada** exclusiva para detecção.

---

## 2. Arquitetura: Duas Camadas SSH

```
                 ┌─────────────────────────────┐
                 │       MCP Tool Call          │
                 │   device="10.0.0.1"          │
                 │   vendor=None (não informado)│
                 └──────────────┬──────────────┘
                                │
                 ┌──────────────▼──────────────┐
                 │     Vendor Resolution        │
                 │                              │
                 │  1. Cache (Redis/Memory)     │
                 │  2. Inventory lookup         │
                 │  3. Auto-Detection Pipeline  │
                 └──────────────┬──────────────┘
                                │
                                │ vendor = "huawei"
                                │
                 ┌──────────────▼──────────────┐
                 │     Driver Selector          │
                 │     get_driver(vendor)        │
                 └──────────────┬──────────────┘
                                │
                 ┌──────────────▼──────────────┐
                 │     Scrapli SSH Engine       │
                 │     (com driver correto)     │
                 └──────────────────────────────┘
```

### Duas Camadas SSH Distintas

| Camada | Biblioteca | Propósito | Requer Driver? |
|--------|-----------|-----------|----------------|
| **Discovery Layer** | Socket puro + AsyncSSH | Detectar vendor sem driver | Não |
| **Automation Layer** | Scrapli (async) | Executar comandos com driver | Sim |

---

## 3. Pipeline de Detecção (4 Estágios)

A detecção segue uma pipeline de fallback, do mais rápido ao mais completo:

```
Device IP
    │
    ▼
┌─────────────────────────────────┐
│  Stage 0: Cache/Inventory       │  ← ~0ms (instantâneo)
│  Já conhecemos este device?     │
│  Cache Redis ou inventário?     │
├─────────────────────────────────┤
│  HIT → return vendor            │
│  MISS → continue                │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│  Stage 1: SSH Banner (Socket)   │  ← ~50-200ms (sem auth)
│  Abrir socket TCP na porta 22   │
│  Ler banner SSH do dispositivo  │
│  Analisar fingerprint           │
├─────────────────────────────────┤
│  MATCH → return vendor          │
│  NO MATCH → continue            │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│  Stage 2: SSH Login + Prompt    │  ← ~1-3s (requer auth)
│  AsyncSSH login genérico        │
│  Analisar formato do prompt     │
│  <Huawei> vs hostname#          │
├─────────────────────────────────┤
│  MATCH → return vendor          │
│  NO MATCH → continue            │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│  Stage 3: Command Fingerprint   │  ← ~3-5s (login + comando)
│  Executar comandos de teste:    │
│  "display version" (Huawei)     │
│  "show version" (Datacom)       │
│  Analisar output                │
├─────────────────────────────────┤
│  MATCH → return vendor          │
│  NO MATCH → return "unknown"    │
└─────────────────────────────────┘
               │
               ▼
         Salvar no Cache
         (vendor_cache[ip] = vendor)
```

---

## 4. Stage 0 — Cache / Inventory Lookup

O estágio mais rápido. Verifica se o vendor já é conhecido.

**Fontes (em ordem):**
1. **Vendor Cache (Redis)** — TTL longo (24h+), persistido entre restarts
2. **Inventory** — arquivo YAML ou Netbox API com vendor pré-configurado
3. **Parâmetro explícito** — usuário pode sempre fornecer `vendor="huawei"`

```python
async def resolve_vendor(device_id: str, vendor: str | None = None) -> str:
    if vendor:
        return vendor

    cached = await vendor_cache.get(device_id)
    if cached:
        return cached

    inventory_entry = await inventory.get_device(device_id)
    if inventory_entry and inventory_entry.vendor:
        return inventory_entry.vendor

    detected = await auto_detect_vendor(device_id)
    await vendor_cache.set(device_id, detected, ttl=86400)
    return detected
```

---

## 5. Stage 1 — SSH Banner Detection (Socket Puro)

O método mais rápido de detecção. **Não requer autenticação.** Basta abrir um socket TCP na porta 22 e ler o banner SSH.

### Como funciona

Quando um cliente SSH conecta na porta 22, o servidor envia imediatamente seu banner de identificação (RFC 4253). Este banner contém informações do vendor.

### Implementação

```python
import asyncio

async def detect_vendor_by_banner(
    host: str,
    port: int = 22,
    timeout: float = 3.0
) -> str | None:
    try:
        reader, writer = await asyncio.wait_for(
            asyncio.open_connection(host, port),
            timeout=timeout
        )
        banner = await asyncio.wait_for(
            reader.readline(),
            timeout=timeout
        )
        writer.close()
        await writer.wait_closed()

        banner_text = banner.decode("utf-8", errors="ignore").strip()
        return match_banner(banner_text)

    except (asyncio.TimeoutError, ConnectionRefusedError, OSError):
        return None
```

### Fingerprint Database

| Banner Pattern | Vendor | Confiança |
|---------------|--------|-----------|
| `SSH-2.0-HUAWEI` | huawei | Alta |
| `SSH-2.0-Huawei` | huawei | Alta |
| `SSH-1.99-HUAWEI` | huawei | Alta |
| `SSH-2.0-DCNOS` | datacom | Alta |
| `SSH-2.0-DmOS` | datacom | Alta |
| `SSH-2.0-DatacomOS` | datacom | Alta |
| `SSH-2.0-OpenSSH` | unknown | Baixa (genérico) |

```python
BANNER_FINGERPRINTS: list[tuple[str, str]] = [
    ("HUAWEI", "huawei"),
    ("Huawei", "huawei"),
    ("DCNOS", "datacom"),
    ("DmOS", "datacom"),
    ("Datacom", "datacom"),
]

def match_banner(banner: str) -> str | None:
    banner_upper = banner.upper()
    for pattern, vendor in BANNER_FINGERPRINTS:
        if pattern.upper() in banner_upper:
            return vendor
    return None
```

### Performance

- **Tempo:** 50-200ms por dispositivo
- **Sem autenticação:** Não precisa de credenciais
- **Paralelo:** 1000 banners em ~2-3 segundos com `asyncio.gather()`
- **Taxa de sucesso:** ~80% dos dispositivos de rede

---

## 6. Stage 2 — SSH Login + Prompt Analysis

Se o banner não for conclusivo, faz login via AsyncSSH (genérico) e analisa o prompt retornado.

### Implementação

```python
import asyncssh

async def detect_vendor_by_prompt(
    host: str,
    username: str,
    password: str,
    timeout: float = 10.0
) -> str | None:
    try:
        async with asyncssh.connect(
            host,
            username=username,
            password=password,
            known_hosts=None,
            login_timeout=timeout,
        ) as conn:
            stdin, stdout, stderr = await conn.open_session(term_type="xterm")

            await asyncio.sleep(1)
            initial_output = stdout.channel.recv(4096).decode("utf-8", errors="ignore")

            return match_prompt(initial_output)

    except (asyncssh.Error, asyncio.TimeoutError, OSError):
        return None
```

### Prompt Fingerprints

| Prompt Pattern | Vendor | Regex |
|---------------|--------|-------|
| `<hostname>` | huawei | `<[\w\-\.]+>\s*$` |
| `[hostname]` | huawei (system-view) | `\[[\w\-\.]+\]\s*$` |
| `hostname#` | datacom | `[\w\-\.]+#\s*$` |
| `hostname(config)#` | datacom (config) | `[\w\-\.]+\(config\)#\s*$` |

```python
import re

PROMPT_FINGERPRINTS: list[tuple[re.Pattern, str]] = [
    (re.compile(r"<[\w\-\.]+>\s*$", re.MULTILINE), "huawei"),
    (re.compile(r"\[[\w\-\.]+\]\s*$", re.MULTILINE), "huawei"),
    (re.compile(r"[\w\-\.]+(?:\([\w\-]+\))?#\s*$", re.MULTILINE), "datacom"),
]

def match_prompt(output: str) -> str | None:
    for pattern, vendor in PROMPT_FINGERPRINTS:
        if pattern.search(output):
            return vendor
    return None
```

### Performance

- **Tempo:** 1-3 segundos (inclui SSH handshake + login)
- **Requer:** Credenciais de acesso
- **Taxa de sucesso:** ~95% dos dispositivos

---

## 7. Stage 3 — Command Fingerprint

Último recurso. Executa comandos de teste e analisa o output para identificar o vendor.

### Implementação

```python
VENDOR_PROBE_COMMANDS: list[tuple[str, str, str]] = [
    ("display version", "Huawei", "huawei"),
    ("display version", "VRP", "huawei"),
    ("show version", "DmOS", "datacom"),
    ("show version", "Datacom", "datacom"),
    ("show inventory", "Datacom", "datacom"),
]

async def detect_vendor_by_command(
    host: str,
    username: str,
    password: str,
    timeout: float = 15.0,
) -> str | None:
    try:
        async with asyncssh.connect(
            host,
            username=username,
            password=password,
            known_hosts=None,
            login_timeout=timeout,
        ) as conn:
            for command, keyword, vendor in VENDOR_PROBE_COMMANDS:
                try:
                    result = await asyncio.wait_for(
                        conn.run(command, check=False),
                        timeout=5.0
                    )
                    if keyword.lower() in result.stdout.lower():
                        return vendor
                except asyncio.TimeoutError:
                    continue

    except (asyncssh.Error, asyncio.TimeoutError, OSError):
        pass

    return None
```

### Performance

- **Tempo:** 3-5 segundos (login + 1-2 comandos)
- **Requer:** Credenciais + permissão de executar comandos
- **Taxa de sucesso:** ~99%

---

## 8. Detecção em Massa (Bulk Discovery)

Para detectar vendor de centenas/milhares de dispositivos simultaneamente:

```python
async def bulk_detect_vendors(
    devices: list[str],
    credentials: Credentials,
    concurrency: int = 100,
) -> dict[str, str]:
    semaphore = asyncio.Semaphore(concurrency)
    results: dict[str, str] = {}

    async def detect_one(host: str):
        async with semaphore:
            vendor = await auto_detect_vendor(host, credentials)
            results[host] = vendor

    await asyncio.gather(
        *[detect_one(host) for host in devices],
        return_exceptions=True
    )
    return results
```

### Performance Estimada (Bulk Banner Only)

| Devices | Concurrency | Tempo Estimado |
|---------|-------------|----------------|
| 100 | 50 | ~1s |
| 500 | 100 | ~2s |
| 1000 | 200 | ~3s |
| 5000 | 500 | ~5s |

---

## 9. Vendor Cache

Uma vez detectado, o vendor é cacheado para nunca mais precisar detectar novamente (a menos que o cache expire).

```python
class VendorCache:
    DEFAULT_TTL = 86400  # 24 horas

    async def get(self, device_id: str) -> str | None:
        return await self.redis.get(f"vendor:{device_id}")

    async def set(self, device_id: str, vendor: str, ttl: int = DEFAULT_TTL):
        await self.redis.set(f"vendor:{device_id}", vendor, ex=ttl)

    async def invalidate(self, device_id: str):
        await self.redis.delete(f"vendor:{device_id}")
```

**Cache key:** `vendor:{device_ip_or_hostname}`
**TTL:** 24h (configurável)
**Invalidação:** Manual ou quando detecção falha com vendor cacheado

---

## 10. Integração com MCP Tools

O parâmetro `vendor` em todas as MCP tools passa a ser **opcional**:

```python
@server.tool()
async def get_interfaces(
    device: str,
    vendor: str | None = None,  # Opcional — auto-detect se não fornecido
) -> list[dict]:
    """Retrieve all interfaces. Vendor is auto-detected if not provided."""
    resolved_vendor = await vendor_resolver.resolve(device, vendor)
    driver = get_driver(resolved_vendor)
    return await driver.get_interfaces()
```

---

## 11. Módulo Structure

```
src/
├── discovery/
│   ├── __init__.py
│   ├── vendor_resolver.py       # Orquestrador principal (resolve_vendor)
│   ├── banner_detector.py       # Stage 1: Socket banner detection
│   ├── prompt_detector.py       # Stage 2: AsyncSSH prompt analysis
│   ├── command_detector.py      # Stage 3: Command fingerprint
│   ├── fingerprint_db.py        # Banner + prompt + command fingerprints
│   └── vendor_cache.py          # Redis cache de vendors detectados
```

---

## 12. Diagrama de Sequência Completo

```
User                MCP Tool          VendorResolver         BannerDetector      AsyncSSH Probe       Cache
 │                    │                    │                       │                    │               │
 │  get_interfaces    │                    │                       │                    │               │
 │  device=10.0.0.1   │                    │                       │                    │               │
 │  vendor=None        │                    │                       │                    │               │
 │──────────────────>│                    │                       │                    │               │
 │                    │  resolve(device)   │                       │                    │               │
 │                    │──────────────────>│                       │                    │               │
 │                    │                    │  cache.get(device)    │                    │               │
 │                    │                    │──────────────────────────────────────────────────────────>│
 │                    │                    │                       │                    │    MISS       │
 │                    │                    │<──────────────────────────────────────────────────────────│
 │                    │                    │                       │                    │               │
 │                    │                    │  detect_banner(ip)    │                    │               │
 │                    │                    │─────────────────────>│                    │               │
 │                    │                    │                       │  TCP :22           │               │
 │                    │                    │                       │  read banner       │               │
 │                    │                    │  vendor="huawei"      │                    │               │
 │                    │                    │<─────────────────────│                    │               │
 │                    │                    │                       │                    │               │
 │                    │                    │  cache.set(device, "huawei")              │               │
 │                    │                    │──────────────────────────────────────────────────────────>│
 │                    │                    │                       │                    │               │
 │                    │  vendor="huawei"   │                       │                    │               │
 │                    │<──────────────────│                       │                    │               │
 │                    │                    │                       │                    │               │
 │                    │  get_driver("huawei")                     │                    │               │
 │                    │  → HuaweiDriver                           │                    │               │
 │                    │  → scrapli SSH                            │                    │               │
 │                    │  → execute command                        │                    │               │
 │                    │                    │                       │                    │               │
 │   interfaces[]     │                    │                       │                    │               │
 │<──────────────────│                    │                       │                    │               │
```

---

## 13. Error Handling

| Cenário | Comportamento |
|---------|--------------|
| Todas as stages falham | Retornar erro `VendorDetectionError` com detalhes |
| Banner = unknown, prompt = match | Usar resultado do prompt (stage 2) |
| Device unreachable | Retornar erro `DeviceUnreachableError` |
| Vendor cacheado incorreto | Invalidar cache, re-detectar |
| Credenciais inválidas | Stages 2-3 falham, tentar apenas banner |

---

## 14. MCP Tool para Discovery

```python
@server.tool()
async def detect_device_vendor(
    device: str,
    force: bool = False,
) -> dict:
    """
    Detect the vendor of a network device.
    Uses SSH banner, prompt analysis, and command fingerprinting.
    Results are cached for 24h. Use force=True to bypass cache.
    """
    if force:
        await vendor_cache.invalidate(device)

    vendor = await vendor_resolver.resolve(device)
    return {
        "device": device,
        "vendor": vendor,
        "cached": not force,
    }

@server.tool()
async def bulk_detect_vendors(
    devices: list[str],
    force: bool = False,
) -> list[dict]:
    """Detect vendor for multiple devices in parallel."""
    results = await discovery.bulk_detect_vendors(devices, force=force)
    return [{"device": d, "vendor": v} for d, v in results.items()]
```
