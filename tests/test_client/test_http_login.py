"""The client signs in again with TP_USERNAME/TP_PASSWORD when the cookie is missing or expired."""

from unittest.mock import AsyncMock, patch

import httpx
import pytest

from tp_mcp.auth.login import LoginResult, LoginStatus
from tp_mcp.auth.storage import set_session_cookie
from tp_mcp.client.http import ErrorCode, TPClient

TOKEN_OK = {"success": True, "token": {"access_token": "bearer-1", "expires_in": 3600}}


@pytest.fixture
def client_with_handler():
    """Build a TPClient whose HTTP calls go to a MockTransport handler."""

    def build(handler):
        client = TPClient()
        client._client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
        client._throttle = AsyncMock()  # no sleeping in tests
        return client

    return build


def cookie_of(request: httpx.Request) -> str:
    return request.headers["Cookie"].split("=", 1)[1]


class TestExpiredCookie:
    async def test_relogin_after_401_then_success(self, monkeypatch, client_with_handler):
        monkeypatch.setenv("TP_AUTH_COOKIE", "old-cookie")
        seen: list[str] = []

        def handler(request: httpx.Request) -> httpx.Response:
            seen.append(cookie_of(request))
            if cookie_of(request) == "old-cookie":
                return httpx.Response(401)
            return httpx.Response(200, json=TOKEN_OK)

        async def fake_login():
            set_session_cookie("new-cookie")
            return LoginResult(LoginStatus.SUCCESS, cookie="new-cookie")

        with patch("tp_mcp.client.http.login_and_store", side_effect=fake_login) as login:
            result = await client_with_handler(handler)._exchange_cookie_for_token()

        assert result.success
        assert seen == ["old-cookie", "new-cookie"]
        login.assert_awaited_once()

    async def test_failed_login_does_not_loop(self, monkeypatch, client_with_handler):
        monkeypatch.setenv("TP_AUTH_COOKIE", "old-cookie")
        calls = 0

        def handler(request: httpx.Request) -> httpx.Response:
            nonlocal calls
            calls += 1
            return httpx.Response(401)

        bad = LoginResult(LoginStatus.INVALID_CREDENTIALS, message="rejected")
        with patch("tp_mcp.client.http.login_and_store", AsyncMock(return_value=bad)) as login:
            result = await client_with_handler(handler)._exchange_cookie_for_token()

        assert not result.success
        assert result.error_code == ErrorCode.AUTH_EXPIRED
        assert calls == 1
        login.assert_awaited_once()

    async def test_login_succeeds_but_cookie_still_rejected_stops_after_one_retry(
        self, monkeypatch, client_with_handler
    ):
        monkeypatch.setenv("TP_AUTH_COOKIE", "old-cookie")
        calls = 0

        def handler(request: httpx.Request) -> httpx.Response:
            nonlocal calls
            calls += 1
            return httpx.Response(401)

        ok = LoginResult(LoginStatus.SUCCESS, cookie="still-bad")
        with patch("tp_mcp.client.http.login_and_store", AsyncMock(return_value=ok)) as login:
            result = await client_with_handler(handler)._exchange_cookie_for_token()

        assert result.error_code == ErrorCode.AUTH_EXPIRED
        assert calls == 2
        login.assert_awaited_once()


class TestNoCookie:
    async def test_signs_in_when_no_cookie_is_stored(self, monkeypatch, client_with_handler):
        monkeypatch.delenv("TP_AUTH_COOKIE", raising=False)
        from tp_mcp.auth.keyring import CredentialResult

        missing = CredentialResult(success=False, message="none")
        have = CredentialResult(success=True, message="ok", cookie="fresh")
        creds = iter([missing, have])

        def handler(request: httpx.Request) -> httpx.Response:
            return httpx.Response(200, json=TOKEN_OK)

        ok = LoginResult(LoginStatus.SUCCESS, cookie="fresh")
        with patch("tp_mcp.client.http.get_credential", side_effect=lambda: next(creds)), \
                patch("tp_mcp.client.http.login_and_store", AsyncMock(return_value=ok)):
            result = await client_with_handler(handler)._exchange_cookie_for_token()

        assert result.success

    async def test_login_error_message_is_surfaced(self, monkeypatch, client_with_handler):
        monkeypatch.delenv("TP_AUTH_COOKIE", raising=False)
        from tp_mcp.auth.keyring import CredentialResult

        missing = CredentialResult(success=False, message="none")
        mfa = LoginResult(LoginStatus.MFA_REQUIRED, message="second factor needed")

        with patch("tp_mcp.client.http.get_credential", return_value=missing), \
                patch("tp_mcp.client.http.login_and_store", AsyncMock(return_value=mfa)):
            result = await client_with_handler(lambda r: httpx.Response(200))._exchange_cookie_for_token()

        assert not result.success
        assert result.message == "second factor needed"

    async def test_hint_mentions_env_variables_when_nothing_is_configured(self, monkeypatch, client_with_handler):
        monkeypatch.delenv("TP_AUTH_COOKIE", raising=False)
        from tp_mcp.auth.keyring import CredentialResult

        missing = CredentialResult(success=False, message="none")
        nothing = LoginResult(LoginStatus.NO_CREDENTIALS)

        with patch("tp_mcp.client.http.get_credential", return_value=missing), \
                patch("tp_mcp.client.http.login_and_store", AsyncMock(return_value=nothing)):
            result = await client_with_handler(lambda r: httpx.Response(200))._exchange_cookie_for_token()

        assert result.error_code == ErrorCode.AUTH_INVALID
        assert "TP_USERNAME" in result.message
