"""TOOL-01: tp_auth_status - Check authentication status."""

from typing import Any

from tp_mcp.auth import AuthStatus, get_credential, get_storage_backend, login_and_store, validate_auth


async def tp_auth_status() -> dict[str, Any]:
    """Check TrainingPeaks authentication status.

    Returns:
        Dict with auth status, athlete_id if valid, and any action needed.
    """
    cred = get_credential()

    if not cred.success or not cred.cookie:
        # With TP_USERNAME / TP_PASSWORD configured the server can sign in by itself.
        login = await login_and_store()
        if login.is_success:
            cred = get_credential()
        else:
            return {
                "valid": False,
                "athlete_id": None,
                "message": "No credential stored" if login.message.startswith("Set ") else login.message,
                "action_needed": "Run 'tp-mcp auth' to authenticate, or set TP_USERNAME and TP_PASSWORD",
            }

    result = await validate_auth(cred.cookie)

    if result.is_valid:
        return {
            "valid": True,
            "athlete_id": result.athlete_id,
            "email": result.email,
            "storage": get_storage_backend(),
            "message": "Authentication valid",
            "action_needed": None,
        }

    action_map = {
        AuthStatus.EXPIRED: "Session expired. Run 'tp-mcp auth' to re-authenticate.",
        AuthStatus.INVALID: "Invalid credentials. Run 'tp-mcp auth' to re-authenticate.",
        AuthStatus.NETWORK_ERROR: "Network error. Check connection and retry.",
    }

    return {
        "valid": False,
        "athlete_id": None,
        "message": result.message,
        "action_needed": action_map.get(result.status, "Run 'tp-mcp auth' to authenticate"),
    }
