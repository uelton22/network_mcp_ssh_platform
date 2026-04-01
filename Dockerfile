# ============================================================
# Network Digital Twin Platform — Dockerfile
# ============================================================
# Multi-stage build for optimized production image
# ============================================================

# --- Stage 1: Builder ---
FROM python:3.12-slim AS builder

WORKDIR /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc libffi-dev && \
    rm -rf /var/lib/apt/lists/*

COPY pyproject.toml ./

RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir --prefix=/install ".[dev]" && \
    pip install --no-cache-dir --prefix=/install uvicorn httpx-sse

# --- Stage 2: Runtime ---
FROM python:3.12-slim AS runtime

WORKDIR /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends openssh-client iputils-ping curl && \
    rm -rf /var/lib/apt/lists/* && \
    groupadd -r appuser && useradd -r -g appuser appuser

COPY --from=builder /install /usr/local

COPY src/ ./src/
COPY tests/ ./tests/
COPY pyproject.toml ./

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONPATH=/app

RUN chmod -R a+rw /usr/local/lib/python3.12/site-packages/ttp/ 2>/dev/null || true

EXPOSE 8010

USER appuser

CMD ["python", "-m", "src.mcp_server.server"]
