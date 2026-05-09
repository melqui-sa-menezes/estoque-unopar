# syntax=docker/dockerfile:1.7
FROM python:3.14-slim AS base

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=1 \
    PYTHONPATH=/app/src

# Bibliotecas de sistema necessárias para psycopg (Postgres) e healthchecks.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        libpq5 \
        curl \
    && rm -rf /var/lib/apt/lists/*

# uv via imagem oficial (binário estático).
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /usr/local/bin/

WORKDIR /app

# Diretório para SQLite quando rodando sem Postgres.
RUN mkdir -p /app/data

# Instala dependências antes de copiar o código para aproveitar cache de camadas.
COPY pyproject.toml ./
COPY uv.lock* ./
RUN uv sync --frozen --no-install-project --all-groups 2>/dev/null \
    || uv sync --all-groups

# Código da aplicação.
COPY manage.py ./
COPY src/ ./src/

EXPOSE 8000

CMD ["uv", "run", "python", "manage.py", "runserver", "0.0.0.0:8000"]
