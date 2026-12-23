FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app
COPY pyproject.toml README.md server.json LICENSE ./
COPY mcp_ai_guardrails ./mcp_ai_guardrails

RUN pip install --no-cache-dir . && \
    useradd --create-home --shell /bin/sh mcpuser

USER mcpuser
ENTRYPOINT ["mcp-ai-guardrails"]
