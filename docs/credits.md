# Credits

This project is a fork of **[JamsusMaximus/trainingpeaks-mcp](https://github.com/JamsusMaximus/trainingpeaks-mcp)**
by James, under the MIT licence. The original author wrote the server, the cookie-based
authentication, the API client and the 80-plus workout, calendar, analysis, settings, strength,
library and coach tools that make up most of this code.

Added in this fork by [sqerison](https://github.com/sqerison):

- Username and password login (`src/tp_mcp/auth/login.py`, `session.py`): the `TrainingPeaksLogin`
  class, automatic sign-in on start-up and after cookie expiry, `.env` and `TP_ENV_FILE` loading,
  `tp-mcp login`, login-first `tp_refresh_auth`.
- Docker and Docker Compose.
- Tool profiles (`TP_MCP_PROFILE=feedback`) and `tp_log_workout_feedback`.
- Gear on workouts, richer equipment tools, and the fix that makes `tp_create_equipment` save.
- [API notes](API.md), [public deployment guide](DEPLOYMENT.md), and the tests for all of the above.

Copyright is held by the original author and by sqerison for the changes above. See `LICENSE`.

This is an unofficial project and is not affiliated with TrainingPeaks.
