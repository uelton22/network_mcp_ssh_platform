# Autenticação — Network Digital Twin Platform

> Version: 1.0.0
> Status: Stable
> Last Updated: 2026-03-06

---

## 1. Visão Geral

O MCP Server utiliza autenticação baseada em **API Key** para proteger todos os endpoints quando exposto em redes públicas, Kubernetes ou integração entre projetos.

```
  Cliente (Cursor, Python, Go, IA)
      │
      │  Authorization: Bearer ndt_xxxxx...
      │  ou
      │  X-API-Key: ndt_xxxxx...
      │
      ▼
┌─────────────────────────────────┐
│    ASGI Middleware (Auth)        │
│                                 │
│  1. Path público? → libera      │
│  2. Extrai API Key do header    │
│  3. SHA-256(key) == hash?       │
│  4. Rate limit ok?              │
│  5. ✓ Autorizado                │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│         MCP Server (SSE)        │
│         77 Tools disponíveis    │
└─────────────────────────────────┘
```

### Princípios de Segurança

- **Keys nunca são armazenadas em texto claro** — apenas o hash SHA-256 é configurado no servidor
- **Constant-time comparison** — proteção contra timing attacks via `hmac.compare_digest`
- **Prefixo `ndt_`** — permite identificação visual e detecção por secret scanners (GitHub, GitLab, etc.)
- **Múltiplas keys simultâneas** — suporta rotação sem downtime
- **Rate limiting por key** — proteção contra abuso (opcional)
- **Endpoints de health públicos** — compatíveis com Kubernetes probes

---

## 2. Configuração

### 2.1 Variáveis de Ambiente

| Variável | Tipo | Default | Descrição |
|---|---|---|---|
| `MCP_AUTH_ENABLED` | `bool` | `true` | Ativa/desativa a autenticação |
| `MCP_API_KEY_HASHES` | `string` | `""` | Hashes SHA-256 das keys válidas (separados por vírgula) |
| `MCP_AUTH_RATE_LIMIT_RPM` | `int` | `0` | Limite de requests por minuto por key (`0` = ilimitado) |

### 2.2 Comportamento por Estado

| `MCP_AUTH_ENABLED` | `MCP_API_KEY_HASHES` | Resultado |
|---|---|---|
| `false` | qualquer | Acesso livre (modo desenvolvimento) |
| `true` | vazio | Erro 500 — server misconfigured |
| `true` | hash(es) configurado(s) | Autenticação ativa |

---

## 3. Gerando API Keys

### 3.1 Gerar uma nova key

```bash
docker compose run --rm app python -m src.mcp_server.auth generate-key
```

Saída:

```
============================================================
  NEW API KEY GENERATED
============================================================

  API Key (give to client — store securely):
    ndt_p2b6EZlAp3tAx_XLvEseOICpXDJKaETBjIe1ZOyigZ0

  SHA-256 Hash (add to MCP_API_KEY_HASHES):
    c27861a1776d94aaa4ff0c6fb8864ec9e58998017635ed9b80c3e73163996dc6

  Add to your .env or K8s secret:
    MCP_API_KEY_HASHES="c27861a1776d94aaa4ff0c6fb8864ec9e58998017635ed9b80c3e73163996dc6"

============================================================
```

> **Importante:** A API Key é exibida **apenas uma vez**. Copie e armazene em local seguro (vault, password manager). O servidor armazena somente o hash.

### 3.2 Calcular o hash de uma key existente

```bash
docker compose run --rm app python -m src.mcp_server.auth hash-key "ndt_sua_key_aqui"
```

### 3.3 Verificar se uma key está configurada

```bash
docker compose run --rm app python -m src.mcp_server.auth verify-key "ndt_sua_key_aqui"
```

---

## 4. Configurando no Servidor

### 4.1 Docker Compose (Desenvolvimento/Produção)

Edite o arquivo `.env`:

```env
MCP_AUTH_ENABLED=true
MCP_API_KEY_HASHES=c27861a1776d94aaa4ff0c6fb8864ec9e58998017635ed9b80c3e73163996dc6
```

Para múltiplas keys (ex.: uma por cliente/sistema):

```env
MCP_API_KEY_HASHES=hash_key_cliente_a,hash_key_cliente_b,hash_key_sistema_monitoring
```

Reinicie o servidor:

```bash
docker compose up -d app
```

### 4.2 Kubernetes

Crie um Secret com os hashes:

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: mcp-auth
  namespace: network-platform
type: Opaque
stringData:
  MCP_AUTH_ENABLED: "true"
  MCP_API_KEY_HASHES: "hash1,hash2,hash3"
  MCP_AUTH_RATE_LIMIT_RPM: "60"
```

Referencie no Deployment:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: network-mcp-platform
spec:
  template:
    spec:
      containers:
        - name: mcp-server
          image: network-mcp-platform:latest
          ports:
            - containerPort: 8010
          envFrom:
            - secretRef:
                name: mcp-auth
          livenessProbe:
            httpGet:
              path: /healthz
              port: 8010
            initialDelaySeconds: 10
            periodSeconds: 30
          readinessProbe:
            httpGet:
              path: /readyz
              port: 8010
            initialDelaySeconds: 5
            periodSeconds: 10
```

---

## 5. Endpoints

### 5.1 Endpoints Públicos (sem autenticação)

Esses endpoints são acessíveis **sem API key**, mesmo com autenticação ativa:

| Endpoint | Método | Descrição |
|---|---|---|
| `/health` | GET | Health check geral |
| `/healthz` | GET | Kubernetes liveness probe |
| `/ready` | GET | Readiness check |
| `/readyz` | GET | Kubernetes readiness probe |

Resposta:

```json
{
  "status": "healthy",
  "auth_enabled": true
}
```

### 5.2 Endpoints Protegidos (requerem API key)

Todos os demais endpoints requerem autenticação quando `MCP_AUTH_ENABLED=true`:

| Endpoint | Método | Descrição |
|---|---|---|
| `/sse` | GET | Conexão SSE (Server-Sent Events) |
| `/messages/` | POST | Envio de mensagens MCP |

---

## 6. Autenticando como Cliente

O cliente deve enviar a API Key em **uma** das seguintes formas:

### 6.1 Via `Authorization` Header (recomendado)

```bash
curl -H "Authorization: Bearer ndt_sua_key_aqui" http://host:8010/sse
```

### 6.2 Via `X-API-Key` Header

```bash
curl -H "X-API-Key: ndt_sua_key_aqui" http://host:8010/sse
```

### 6.3 Exemplo em Python

```python
import httpx

API_KEY = "ndt_sua_key_aqui"
MCP_URL = "http://mcp-server:8010"

headers = {"Authorization": f"Bearer {API_KEY}"}

# SSE connection
with httpx.stream("GET", f"{MCP_URL}/sse", headers=headers) as response:
    for line in response.iter_lines():
        print(line)
```

### 6.4 Configuração no Cursor IDE (`.cursor/mcp.json`)

```json
{
  "mcpServers": {
    "network-digital-twin": {
      "url": "http://host:8010/sse",
      "headers": {
        "Authorization": "Bearer ndt_sua_key_aqui"
      }
    }
  }
}
```

---

## 7. Respostas de Erro

### 401 Unauthorized — Key ausente

```json
{
  "error": "unauthorized",
  "message": "API key required. Provide via 'Authorization: Bearer <key>' or 'X-API-Key: <key>' header.",
  "timestamp": 1709812345.678
}
```

### 403 Forbidden — Key inválida

```json
{
  "error": "forbidden",
  "message": "Invalid API key.",
  "timestamp": 1709812345.678
}
```

### 429 Too Many Requests — Rate limit excedido

```json
{
  "error": "rate_limit_exceeded",
  "message": "Too many requests. Try again later.",
  "timestamp": 1709812345.678
}
```

Header adicional na resposta quando rate limit está ativo:

```
X-RateLimit-Remaining: 42
```

### 500 Server Misconfigured — Auth ativo sem keys

```json
{
  "error": "server_misconfigured",
  "message": "Authentication is enabled but no API keys are configured.",
  "timestamp": 1709812345.678
}
```

---

## 8. Rotação de Keys

Para rotacionar keys sem downtime:

1. **Gere uma nova key:**

```bash
docker compose run --rm app python -m src.mcp_server.auth generate-key
```

2. **Adicione o novo hash sem remover o antigo:**

```env
MCP_API_KEY_HASHES=hash_antigo,hash_novo
```

3. **Reinicie o servidor:**

```bash
docker compose up -d app
```

4. **Atualize os clientes** para usar a nova key.

5. **Remova o hash antigo** após todos os clientes migrarem:

```env
MCP_API_KEY_HASHES=hash_novo
```

6. **Reinicie novamente** para aplicar.

---

## 9. Boas Práticas

| Prática | Descrição |
|---|---|
| **Nunca commitar keys** | Adicione `.env` ao `.gitignore`. Use Kubernetes Secrets ou Vault em produção |
| **Uma key por consumidor** | Gere keys separadas para cada sistema/cliente que consome o MCP |
| **Ative rate limiting** | Em produção, defina `MCP_AUTH_RATE_LIMIT_RPM` para proteger contra abuso |
| **Monitore os logs** | Tentativas de acesso com key inválida são logadas como warning |
| **Rotacione periodicamente** | Troque as keys a cada 90 dias ou em caso de comprometimento |
| **Desative em dev** | Use `MCP_AUTH_ENABLED=false` em ambiente local para facilitar o desenvolvimento |

---

## 10. Estrutura do Código

```
src/mcp_server/auth/
├── __init__.py          # Exports do pacote
├── __main__.py          # CLI: generate-key, hash-key, verify-key
├── api_key_manager.py   # Geração, hashing SHA-256, validação, rate limiting
├── middleware.py         # ASGI middleware Starlette
└── settings.py          # Configurações via variáveis de ambiente
```

### Fluxo do Middleware

```
Request → APIKeyAuthMiddleware.dispatch()
  │
  ├── Auth desabilitado? → passa direto
  ├── Path público (/health, /healthz)? → passa direto
  ├── Sem key configurada no servidor? → 500
  ├── Sem key no request? → 401
  ├── Key inválida (hash não confere)? → 403
  ├── Rate limit excedido? → 429
  └── ✓ Autorizado → request prossegue → adiciona X-RateLimit-Remaining
```
