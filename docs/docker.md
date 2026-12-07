# Docker

```bash
cp .env.example .env            # fill in TP_USERNAME and TP_PASSWORD
docker compose build
docker compose run --rm -T tp-mcp
```

The server speaks MCP over stdin and stdout, so your MCP client starts it. It is not left running.
Point the client at the same command.

```json
{
  "mcpServers": {
    "trainingpeaks": {
      "command": "docker",
      "args": ["compose", "-f", "/path/to/trainingpeaks-mcp/docker-compose.yml", "run", "--rm", "-T", "tp-mcp"]
    }
  }
}
```

Without Compose: `docker run -i --rm --env-file .env tp-mcp:local` after `docker compose build`.

## What the container does

- Runs as an unprivileged user with a read-only filesystem, all capabilities dropped and
  `no-new-privileges`.
- Publishes no ports and keeps no state. Each client session starts a fresh container.
- Takes credentials only from the environment (`.env` through `env_file`). Nothing secret is baked
  into the image.
- Signs in at start-up and again whenever the cookie expires.
- `TP_MCP_PROFILE` in `.env` or the shell chooses the [tool profile](profiles.md).

!!! note
    Compose v2.2 and older has no `-i` flag for `run`. Stdin is attached by default and `-T` only
    disables the pseudo-terminal.

To expose the server to claude.ai or a phone, put a gateway in front of it. See
[Public deployment](DEPLOYMENT.md).
