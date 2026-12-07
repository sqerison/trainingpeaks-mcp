# TrainingPeaks MCP

An [MCP](https://modelcontextprotocol.io) server that lets Claude and other AI assistants read and
update your TrainingPeaks account: workouts, calendar, fitness trends, gear, health metrics.

This is a fork of [JamsusMaximus/trainingpeaks-mcp](https://github.com/JamsusMaximus/trainingpeaks-mcp)
(MIT). The fork adds:

| Addition | What it gives you | Page |
|----------|-------------------|------|
| Username and password login | No browser, no copied cookies. Works on macOS, Linux, Windows and in containers. The server signs in again by itself when the cookie expires. | [Sign in and connect](quickstart.md) |
| Docker and Compose | `docker compose run --rm -T tp-mcp`, unprivileged, read-only, no ports. | [Docker](docker.md) |
| Every tool, with approvals | All tools are available by default; set Claude's per-tool "needs approval" for writes. An optional `feedback` profile restricts the server itself. | [Tools and approvals](profiles.md) |
| Gear on workouts | Attach a shoe or bike to a workout. `tp_create_equipment` now actually saves. | [Gear](gear.md) |

No approval from TrainingPeaks is needed. The official API is for approved partners only. This server
signs in the way the website does and talks to the same `tpapi.trainingpeaks.com` the web app uses.

## Who it is for

- **Athletes with a coach.** The trainer writes the plan, you tell the AI how the session went, and it
  records RPE, feeling, a comment and the shoes. With the `feedback` profile it cannot change the plan.
  See the [debrief workflow](debrief-workflow.md).
- **Self-coached athletes.** Use the `full` profile to build structured workouts, move sessions, and
  update zones in conversation.
- **Coaches.** The coach tools list athletes and groups.

## Five-minute start

```bash
git clone https://github.com/sqerison/trainingpeaks-mcp.git
cd trainingpeaks-mcp
python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .
cp .env.example .env                                 # Windows: copy .env.example .env
# edit .env: TP_USERNAME, TP_PASSWORD, TP_MCP_PROFILE=feedback
tp-mcp login
tp-mcp config                                        # prints the Claude Desktop snippet
```

Details and other client setups: [Sign in and connect](quickstart.md).

## Limits to know first

- **Two-factor authentication is not supported** for password login. The server reports `mfa_required`.
  Sign in once in a browser and use the session cookie instead. See [quickstart](quickstart.md#accounts-with-mfa).
- Accounts created with Google, Apple or Facebook have no password. Use "Forgot password" on the
  TrainingPeaks login page to set one.
- Gear management may need a Premium account. On a free account the API accepts the request and
  stores nothing; the server then returns `NOT_SAVED`.
- TrainingPeaks has no public API for individual accounts, so field names and endpoints can change
  without notice. [API notes](API.md) records what was checked and when.
