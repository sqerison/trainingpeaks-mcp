"""tp_refresh_auth prefers a username/password login and falls back to the browser."""

from unittest.mock import AsyncMock, patch

from tp_mcp.auth import AuthResult, AuthStatus
from tp_mcp.auth.browser import BrowserCookieResult
from tp_mcp.auth.login import LoginResult, LoginStatus
from tp_mcp.tools.refresh_auth import tp_refresh_auth


async def test_login_success_skips_the_browser():
    ok = LoginResult(LoginStatus.SUCCESS, cookie="cookie-abc")
    valid = AuthResult(status=AuthStatus.VALID, athlete_id=7, email="a@example.com")

    with patch("tp_mcp.tools.refresh_auth.login_and_store", AsyncMock(return_value=ok)), \
            patch("tp_mcp.tools.refresh_auth.validate_auth", AsyncMock(return_value=valid)), \
            patch("tp_mcp.tools.refresh_auth.extract_tp_cookie") as browser:
        result = await tp_refresh_auth()

    assert result["success"] is True
    assert "username and password" in result["message"]
    assert result["athlete_id"] == 7
    assert "cookie-abc" not in str(result)
    browser.assert_not_called()


async def test_no_credentials_falls_back_to_the_browser_with_the_old_message():
    nothing = LoginResult(LoginStatus.NO_CREDENTIALS)
    fail = BrowserCookieResult(success=False, message="no cookie in any browser")

    with patch("tp_mcp.tools.refresh_auth.login_and_store", AsyncMock(return_value=nothing)), \
            patch("tp_mcp.tools.refresh_auth.extract_tp_cookie", return_value=fail):
        result = await tp_refresh_auth()

    assert result["success"] is False
    assert result["details"] == "no cookie in any browser"


async def test_rejected_login_is_reported_next_to_the_browser_failure():
    rejected = LoginResult(LoginStatus.INVALID_CREDENTIALS, message="TrainingPeaks rejected the username or password.")
    fail = BrowserCookieResult(success=False, message="no cookie in any browser")

    with patch("tp_mcp.tools.refresh_auth.login_and_store", AsyncMock(return_value=rejected)), \
            patch("tp_mcp.tools.refresh_auth.extract_tp_cookie", return_value=fail):
        result = await tp_refresh_auth()

    assert result["success"] is False
    assert "rejected the username or password" in result["details"]
    assert "no cookie in any browser" in result["details"]
