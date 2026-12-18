FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

COPY . .
RUN uv sync --frozen --no-dev
RUN uv run python -c "from app.retrieval.embeddings import embed_text; embed_text('warmup')"

EXPOSE 8000
CMD ["sh", "-c", "uv run alembic upgrade head && uv run python -m ingest.load && uv run python -m ingest.dedupe && uv run uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
