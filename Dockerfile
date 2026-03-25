# =============================================================================
# Stage 1 — builder: install Python dependencies via uv
# =============================================================================
FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim AS builder

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

WORKDIR /app

# Build-time system dependencies (needed to compile psycopg2, Pillow, etc.)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    libjpeg-dev \
    zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy only dependency files first — this layer is cached unless deps change
COPY pyproject.toml uv.lock* ./

# Install production dependencies without installing the project itself.
# --no-install-project skips editable install of the app (not a library).
RUN uv sync --no-dev --no-install-project

# Copy the rest of the source
COPY . .


# =============================================================================
# Stage 2 — final: lean runtime image
# =============================================================================
FROM python:3.13-slim AS final

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app

# Runtime-only system libraries
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    libjpeg62-turbo \
    && rm -rf /var/lib/apt/lists/*

# Copy the virtualenv and source from builder
COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app .

# Create directories that are bind-mounted as volumes (idempotent)
RUN mkdir -p /app/media /app/staticfiles

EXPOSE 8000

# Default command (overridden per-service in docker-compose.yml)
CMD ["gunicorn", "core.wsgi:application", \
     "--bind", "0.0.0.0:8000", \
     "--workers", "2", \
     "--timeout", "120", \
     "--access-logfile", "-"]
