"""Keep the session alive: log in with a username/password and remember the cookie."""

import contextlib

from tp_mcp.auth.login import LoginResult, login_with_env
from tp_mcp.auth.storage import set_session_cookie, store_credential


async def login_and_store() -> LoginResult:
    """Sign in with ``TP_USERNAME`` / ``TP_PASSWORD`` and make the cookie the active credential.

    The cookie is kept in memory for this process and, best effort, saved to the keyring or the
    encrypted file so ``tp-mcp auth-status`` sees it too. Failures never raise.

    Returns:
        LoginResult from the login attempt (no cookie value in its message).
    """
    result = await login_with_env()
    if result.is_success and result.cookie:
        set_session_cookie(result.cookie)
        # Persistence is a convenience; the in-memory cookie is enough.
        with contextlib.suppress(Exception):
            store_credential(result.cookie)
    return result
