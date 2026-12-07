#!/bin/bash
# Start the TrainingPeaks MCP (safe profile) with a session cookie kept fresh by tp_login.py.
# Credentials live in ~/.config/tp-mcp/login.env (chmod 600); the cookie in ~/.config/tp-mcp/cookie.
set -euo pipefail
CONF="$HOME/.config/tp-mcp"
LOGIN="/Users/sqerison/projects/pet-project/garmin-analytics/infra/trainingpeaks/tp_login.py"
if [ ! -s "$CONF/cookie" ] || [ -n "$(find "$CONF/cookie" -mtime +7 2>/dev/null)" ]; then
  uv run --quiet --with httpx python "$LOGIN" >&2 || echo "tp login failed, trying the old cookie" >&2
fi
export TP_AUTH_COOKIE="$(cat "$CONF/cookie")"
export TP_MCP_SKIP_STARTUP_VALIDATION=1
exec "$(dirname "$0")/../.venv/bin/tp-mcp" serve
