# Docker

A multi-architecture image (amd64 and arm64) is published to GitHub Container Registry on every push to
`main` and every `v*` tag. Nothing to build.

## Run the published image

Pass the login as environment variables. No `.env` file or volume is needed:

```bash
docker run -i --rm \
  -e TP_USERNAME -e TP_PASSWORD \
  -e TP_MCP_PROFILE=feedback \
  ghcr.io/sqerison/trainingpeaks-mcp:latest
```

`-e NAME` without a value forwards the variable from your shell; `-e NAME=value` sets it. Prefer the
first form so the password does not land in your shell history. The variables are:

| Variable | Meaning |
|----------|---------|
| `TP_USERNAME`, `TP_PASSWORD` | Your TrainingPeaks login. The server signs in itself and again when the cookie expires |
| `TP_AUTH_COOKIE` | Alternative to the login: a `Production_tpAuth` cookie (for accounts with MFA) |
| `TP_MCP_PROFILE` | `full` (default) or `feedback`, see [Tools and approvals](profiles.md) |

Tags: `latest` (main), `X.Y.Z` and `X.Y` (releases), `sha-<commit>`.

## Docker Compose

```bash
cp .env.example .env            # fill in TP_USERNAME and TP_PASSWORD
docker compose run --rm -T tp-mcp
```

Compose reads `.env` for the values in `docker-compose.yml`, so the same works with the shell instead:

```bash
TP_USERNAME=me TP_PASSWORD=secret TP_MCP_PROFILE=feedback docker compose run --rm -T tp-mcp
```

To build the image from your checkout instead of pulling it: `docker compose build`, or set
`TP_MCP_IMAGE=tp-mcp:local` after `docker build -t tp-mcp:local .`.

## Client configuration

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

With the published image and no Compose file:

```json
{
  "mcpServers": {
    "trainingpeaks": {
      "command": "docker",
      "args": ["run", "-i", "--rm", "-e", "TP_USERNAME", "-e", "TP_PASSWORD", "-e", "TP_MCP_PROFILE=feedback", "ghcr.io/sqerison/trainingpeaks-mcp:latest"],
      "env": { "TP_USERNAME": "your-username", "TP_PASSWORD": "your-password" }
    }
  }
}
```

Claude Desktop passes the `env` block to the `docker` process, and `-e NAME` forwards it into the container.

## What the container does

- Runs as an unprivileged user with a read-only filesystem, all capabilities dropped and
  `no-new-privileges`.
- Publishes no ports and keeps no state. Each client session starts a fresh container.
- Takes credentials only from environment variables (`-e`, or Compose reading `.env`). Nothing secret is baked
  into the image.
- Signs in at start-up and again whenever the cookie expires.
- `TP_MCP_PROFILE` can restrict the server, see [Tools and approvals](profiles.md).

!!! note
    Compose v2.2 and older has no `-i` flag for `run`. Stdin is attached by default and `-T` only
    disables the pseudo-terminal.

To expose the server to claude.ai or a phone, put a gateway in front of it. See
[Public deployment](DEPLOYMENT.md).
