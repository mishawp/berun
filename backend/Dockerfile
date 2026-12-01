FROM ghcr.io/astral-sh/uv:0.12.19 AS uv
FROM python:3.14-slim AS base

COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app
ENV UV_PYTHON_DOWNLOADS=never UV_LINK_MODE=copy PATH="/app/.venv/bin:$PATH"
COPY pyproject.toml uv.lock ./

FROM base AS test
RUN uv sync --locked --no-install-project
COPY src ./src
COPY tests ./tests
RUN uv sync --locked --no-editable
CMD ["pytest", "-q"]

FROM base AS runtime
RUN uv sync --locked --no-install-project --no-dev
COPY src ./src
RUN uv sync --locked --no-dev --no-editable

RUN useradd --system --create-home berun
USER berun
EXPOSE 8000
CMD ["uvicorn", "berun.main:app", "--host", "0.0.0.0", "--port", "8000", "--forwarded-allow-ips", "*"]
