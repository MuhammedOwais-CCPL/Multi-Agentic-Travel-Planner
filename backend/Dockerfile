# ---------------------------------------------------------------------------
# Backend Dockerfile — multi-stage build.
#
# Stage 1 (builder): install dependencies into an isolated virtualenv with
#                    Poetry, so the final image contains no build tooling.
# Stage 2 (runtime): slim image with only the virtualenv + application code,
#                    run as a non-root user.
# ---------------------------------------------------------------------------

# ----------------------------- Builder -------------------------------------
FROM python:3.11-slim AS builder

ENV POETRY_VERSION=2.4.1 \
    POETRY_VIRTUALENVS_IN_PROJECT=true \
    POETRY_NO_INTERACTION=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Install Poetry.
RUN pip install "poetry==${POETRY_VERSION}"

# Install dependencies first (leverages Docker layer caching when only code
# changes). README is referenced by pyproject, so copy it too.
COPY pyproject.toml poetry.lock* README.md ./
RUN poetry install --without dev --no-root

# ----------------------------- Runtime -------------------------------------
FROM python:3.11-slim AS runtime

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app

# Create an unprivileged user (least-privilege principle).
RUN useradd --create-home --uid 1001 appuser

# Copy the prebuilt virtualenv and application source.
COPY --from=builder /app/.venv /app/.venv
COPY . .

USER appuser

EXPOSE 8000

# Basic container healthcheck hitting the liveness endpoint.
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
