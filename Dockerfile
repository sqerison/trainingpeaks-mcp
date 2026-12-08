# TrainingPeaks MCP server (stdio). Run it with an MCP client, see docker-compose.yml.
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    TP_MCP_FILE_DIR=/tmp/tp-mcp

WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY src ./src
RUN pip install .

# Run as an unprivileged user. Credentials come from the environment (see .env.example);
# nothing secret is baked into the image.
RUN useradd --create-home --uid 1000 tp
USER tp

ENTRYPOINT ["tp-mcp"]
CMD ["serve"]
