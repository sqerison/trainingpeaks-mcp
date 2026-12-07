"""Tests for the login session helper and cookie precedence."""

from unittest.mock import AsyncMock, patch

from tp_mcp.auth.login import LoginResult, LoginStatus
from tp_mcp.auth.session import login_and_store
from tp_mcp.auth.storage import get_credential, get_storage_backend, set_session_cookie


class TestLoginAndStore:
    async def test_success_activates_and_persists_the_cookie(self):
        ok = LoginResult(LoginStatus.SUCCESS, cookie="fresh-cookie", message="Signed in.")
        with patch("tp_mcp.auth.session.login_with_env", AsyncMock(return_value=ok)), \
                patch("tp_mcp.auth.session.store_credential") as store:
            result = await login_and_store()

        assert result.is_success
        store.assert_called_once_with("fresh-cookie")
        assert get_credential().cookie == "fresh-cookie"

    async def test_failure_leaves_credentials_untouched(self):
        bad = LoginResult(LoginStatus.INVALID_CREDENTIALS, message="rejected")
        with patch("tp_mcp.auth.session.login_with_env", AsyncMock(return_value=bad)), \
                patch("tp_mcp.auth.session.store_credential") as store:
            result = await login_and_store()

        assert result.status == LoginStatus.INVALID_CREDENTIALS
        store.assert_not_called()
        assert get_storage_backend() != "login"

    async def test_persistence_failure_does_not_raise(self):
        ok = LoginResult(LoginStatus.SUCCESS, cookie="fresh-cookie")
        with patch("tp_mcp.auth.session.login_with_env", AsyncMock(return_value=ok)), \
                patch("tp_mcp.auth.session.store_credential", side_effect=OSError("disk full")):
            result = await login_and_store()

        assert result.is_success
        assert get_credential().cookie == "fresh-cookie"


class TestPrecedence:
    def test_session_cookie_beats_environment(self, monkeypatch):
        monkeypatch.setenv("TP_AUTH_COOKIE", "old-env-cookie")
        assert get_credential().cookie == "old-env-cookie"

        set_session_cookie("new-login-cookie")

        assert get_credential().cookie == "new-login-cookie"
        assert get_storage_backend() == "login"

    def test_clearing_the_session_cookie_restores_environment(self, monkeypatch):
        monkeypatch.setenv("TP_AUTH_COOKIE", "env-cookie")
        set_session_cookie("login-cookie")
        set_session_cookie(None)

        assert get_credential().cookie == "env-cookie"
        assert get_storage_backend() == "environment"
