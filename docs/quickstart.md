# Sign in and connect

## 1. Install

```bash
git clone https://github.com/sqerison/trainingpeaks-mcp.git
cd trainingpeaks-mcp
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e .
```

## 2. Sign in with a username and password

Recommended. No browser involved.

```bash
cp .env.example .env             # Windows: copy .env.example .env
```

Fill in the values you use on [home.trainingpeaks.com/login](https://home.trainingpeaks.com/login):

```dotenv
TP_USERNAME=your-trainingpeaks-username
TP_PASSWORD=your-trainingpeaks-password
TP_MCP_PROFILE=full              # optional; `feedback` restricts the server, see Tools and approvals
```

`.env` is git-ignored. The server reads it from the directory it starts in, or from the file named by
`TP_ENV_FILE`. Variables already set in the environment win over the file.

The server signs in on start-up, on the first request when no cookie is stored, and again whenever
TrainingPeaks says the cookie expired. To check it once from the terminal:

```bash
tp-mcp login          # uses TP_USERNAME / TP_PASSWORD, or asks (password hidden)
tp-mcp auth-status
```

### How the login works

| Step | What happens |
|------|--------------|
| 1 | `GET home.trainingpeaks.com/login` returns the form with a CSRF token |
| 2 | The server posts the form with your username and password |
| 3 | TrainingPeaks sets the `Production_tpAuth` cookie |
| 4 | `GET tpapi.trainingpeaks.com/users/v3/token` swaps the cookie for a one-hour Bearer token, cached in memory and refreshed before it expires |

The code is `src/tp_mcp/auth/login.py`, plain `httpx`, so it behaves the same on every platform. It
returns a status instead of raising: `success`, `invalid_credentials`, `mfa_required`,
`captcha_required`, `page_changed`, `network_error`, `no_credentials`. The password and the cookie never
appear in logs, error messages or tool results.

### Accounts with MFA

Password login cannot answer a verification code. Sign in once in your browser, where MFA happens, and
hand the server the cookie it was issued:

```bash
pip install -e ".[browser]"
tp-mcp auth --from-browser chrome        # or firefox, safari, edge, auto
```

Or copy `Production_tpAuth` from DevTools (Application, Cookies) into `tp-mcp auth`, or export it as
`TP_AUTH_COOKIE`. The cookie lives for several weeks; then repeat.

MFA detection looks for the markers of the login form and has only been tested against synthetic
pages, not a real MFA account.

### Credential order

A cookie from the server's own login comes first, then `TP_AUTH_COOKIE`, then the system keyring, then
the encrypted file.

## 3. Connect a client

### Claude Desktop

```bash
tp-mcp config      # prints a snippet for claude_desktop_config.json
```

Paste it inside `mcpServers` in `~/Library/Application Support/Claude/claude_desktop_config.json`
(macOS) or `%APPDATA%\Claude\claude_desktop_config.json` (Windows), then restart Claude Desktop.

### Claude Code

```bash
claude mcp add trainingpeaks \
  -e TP_ENV_FILE=/path/to/trainingpeaks-mcp/.env \
  -- /path/to/trainingpeaks-mcp/.venv/bin/tp-mcp serve
```

On Windows the command is `...\.venv\Scripts\tp-mcp.exe serve`.

### Check it

Ask the assistant to run `tp_auth_status`. It reports whether the session is valid, which account it
belongs to, and where the credential came from (`login`, environment, keyring or file).

## Troubleshooting

| Symptom | Likely cause |
|---------|--------------|
| `invalid_credentials` | Wrong username or password, or an account that signed up through Google or Apple and has no password yet |
| `mfa_required` | See [Accounts with MFA](#accounts-with-mfa) |
| `captcha_required` | TrainingPeaks started enforcing its captcha for your login. Use the cookie method |
| `page_changed` | The login form changed. Open an issue with the date; the cookie method still works |
| `Cookie expired` with no username set | Add `TP_USERNAME` and `TP_PASSWORD`, or run `tp_refresh_auth` |
