# Stage 1: Builder
FROM python:3.9-slim AS builder

WORKDIR /app

COPY pyproject.toml ./
COPY scripts/ ./scripts/
COPY mcp_server/ ./mcp_server/
COPY plugin/ ./plugin/

RUN pip install --no-cache-dir --prefix=/install .["server"]

# Stage 2: Runtime
FROM python:3.9-slim

WORKDIR /app

COPY --from=builder /install /usr/local
COPY --from=builder /app/scripts/ ./scripts/
COPY --from=builder /app/mcp_server/ ./mcp_server/
COPY --from=builder /app/plugin/ ./plugin/

ENV PYTHONUNBUFFERED=1
ENV OPENCRAB_LLM_CMD=""

EXPOSE 8000

CMD ["uvicorn", "storyboard_kit.server:app", "--host", "0.0.0.0", "--port", "8000"]
