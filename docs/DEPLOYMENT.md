# Deploying the TrainingPeaks MCP

The server speaks MCP over **stdio**: an MCP client starts it as a child process and talks to it through
standard input and output. That makes it private by default (no port, nothing to attack) and means a public
URL needs a small gateway in front. This page lists three ways to run it, from most private to most
reachable, and how to make the public one safe.

| Where the client runs | How to run | Exposure |
|-----------------------|------------|----------|
| Same machine (Claude Desktop, Claude Code) | `tp-mcp serve` with `.env`, or `docker compose run --rm -T tp-mcp` | None |
| Another machine you control | `ssh host tp-mcp serve` as the client's command | SSH only |
| claude.ai custom connector, a phone, a team | Stdio server behind an OAuth gateway on a server (below) | Public URL, OAuth-protected |

## 1. Local

See the README. Put `TP_USERNAME`, `TP_PASSWORD` and `TP_MCP_PROFILE` in `.env` and point the client at
`tp-mcp serve` with `TP_ENV_FILE`. This is the safest option: credentials never leave the machine.

## 2. Public and safe: a gateway in front of the stdio server

claude.ai custom connectors talk to a **remote MCP URL** and expect **OAuth 2.1 with dynamic client
registration**. The server has neither HTTP nor OAuth, so run it behind a gateway that adds both and spawns
the stdio server for each session. A tested setup uses
[sigbit/mcp-auth-proxy](https://github.com/sigbit/mcp-auth-proxy):

```
claude.ai ──https──> Cloudflare ──> nginx ──http──> mcp-auth-proxy :8090 ──stdio──> tp-mcp serve ──> TrainingPeaks
                      (TLS, WAF)    (vhost)          (OAuth 2.1 + DCR,                (feedback profile)
                                                      password login)
```

What the gateway gives you: an OAuth authorization server with dynamic client registration (what
claude.ai needs), a password login page, and bearer-token checks on every MCP request. An unauthenticated
call to `/mcp` is answered `401`.

### Compose service

```yaml
services:
  trainingpeaks:
    build: ./trainingpeaks            # Dockerfile below
    container_name: mcp-trainingpeaks
    restart: unless-stopped
    env_file: ./secrets/trainingpeaks.env     # TP_USERNAME, TP_PASSWORD, TP_MCP_PROFILE=feedback
    read_only: true
    tmpfs: [/tmp]
    cap_drop: [ALL]
    security_opt: ["no-new-privileges:true"]
    mem_limit: 512m
    volumes:
      - ./data/trainingpeaks-auth:/data       # OAuth clients and tokens; owned by uid 1000, mode 700
    networks: [proxy_net]                     # shared with the reverse proxy; no published ports
    command: >
      --listen :8090 --no-auto-tls --data-path /data
      --external-url https://mcp-trainingpeaks.example.com
      --password-hash ${MCP_PASSWORD_HASH}
      -- tp-mcp serve
```

```dockerfile
FROM python:3.12-slim
WORKDIR /build
COPY . .
RUN pip install --no-cache-dir . && rm -rf /build
COPY mcp-auth-proxy /usr/local/bin/mcp-auth-proxy
RUN useradd --create-home --uid 1000 mcp
USER mcp
ENV HOME=/home/mcp TP_MCP_PROFILE=feedback
ENTRYPOINT ["/usr/local/bin/mcp-auth-proxy"]
```

Create the password hash once with bcrypt and keep it in a root-only `.env` next to the compose file
(`MCP_PASSWORD_HASH=...`). Then route a host name to `mcp-trainingpeaks:8090` in your reverse proxy, with
`proxy_buffering off` and a long `proxy_read_timeout` (MCP uses server-sent events), and add the connector
in claude.ai (Settings, Connectors, custom connector) with the URL `https://<host>/mcp`. The first
connection opens the gateway's login page; sign in with the connector password.

### Hardening checklist

**Who can reach it**
- Publish no host port for the container. Reach it only through the reverse proxy on a private network.
- Terminate TLS at a CDN or the proxy. Put the host behind Cloudflare (proxied DNS) so the origin IP is not
  the public face, and use an origin certificate or an allow-list of Cloudflare ranges on the origin.
- Add a Cloudflare rate-limiting or WAF rule on the OAuth endpoints (`/authorize`, `/token`, `/login`) so the
  password cannot be brute-forced. Cloudflare Access (Zero Trust) in front of the host is stronger still, if
  your client can pass an Access service token.
- Use a long random connector password. Store only its bcrypt hash on the server. Use a **separate** hash for
  each connector instead of sharing one across several.

**What it can do**
- Run the `feedback` profile (`TP_MCP_PROFILE=feedback`). A public endpoint should not be able to delete
  workouts, change zones or apply plans. The profile still exposes everything the athlete can read, so decide
  whether you are happy for a connected assistant to see all workouts and health metrics.
- One deployment serves **one TrainingPeaks account** (the one in `TP_USERNAME`). Do not share the connector
  between people; run one container per athlete.

**Secrets**
- Credentials live in `secrets/trainingpeaks.env`, mode `600`, owned by root, outside git and outside the
  image. Never bake them into a Dockerfile or compose file.
- Use a strong, unique TrainingPeaks password. It is the only credential the server stores; the session cookie
  is held in memory and re-created by logging in again.
- Rotate by editing the env file and running `docker compose up -d --force-recreate trainingpeaks`.

**The container**
- Non-root user, read-only root filesystem, no capabilities, `no-new-privileges`, memory limit. State lives
  only in the `/data` volume (OAuth clients and tokens).
- Rebuild regularly to pick up base-image and dependency fixes, and pin the gateway binary version.

**Operations**
- Watch `docker logs` for repeated login failures: that is the first sign of a changed password, MFA being
  switched on, or TrainingPeaks changing its login page.
- The server signs in when it starts and again when TrainingPeaks says the cookie expired, so no cron job is
  needed. With MFA enabled on the account this stops working: see "MFA" in the README.

### File tools on a remote server

`tp_upload_workout_file` reads a path and `tp_download_workout_file` writes one. On a server other people (or text from
other people, such as a coach comment) can reach, that exposes the container's own files, including its environment.
Set `TP_MCP_FILE_DIR` to the only directory these tools may use. The published Docker image sets `/tmp/tp-mcp`; if you
build your own image, set it yourself.

### Verify

Without a token the gateway must refuse:

```bash
curl -s -o /dev/null -w '%{http_code}\n' -X POST -H 'Content-Type: application/json' -d '{}' https://<host>/mcp   # 401
curl -s https://<host>/.well-known/oauth-authorization-server | head -c 200                                       # metadata
```

To exercise the inner server without OAuth, run the image with the entrypoint overridden:
`docker run --rm -i --entrypoint tp-mcp --env-file secrets/trainingpeaks.env <image> serve` and send an
`initialize` and a `tools/list` request on stdin.

## 3. If you want to host it without a gateway

Possible but not provided: add a Streamable HTTP transport to the server and validate bearer tokens
yourself. The gateway approach keeps authentication out of this codebase, which is why it is the
recommended route.
