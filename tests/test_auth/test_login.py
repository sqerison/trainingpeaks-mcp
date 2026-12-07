"""Tests for username/password login (no real network: httpx.MockTransport)."""

import httpx

from tp_mcp.auth.login import (
    COOKIE_NAME,
    LOGIN_URL,
    LoginCredentials,
    LoginStatus,
    TrainingPeaksLogin,
    credentials_from_env,
    load_env_file,
)

LOGIN_PAGE = """
<form action="https://home.trainingpeaks.com/login" method="post" name="login-form">
<input name="__RequestVerificationToken" type="hidden" value="csrf-token-123" />
<input type="hidden" name="CaptchaHidden" value="true" />
<input id="captcha-token" name="CaptchaToken" type="hidden" value="" />
<input id="SelectedMfaMethod" name="SelectedMfaMethod" type="hidden" value="" />
<input id="Username" name="Username" type="text" />
<input id="Password" name="Password" type="password" />
</form>
"""

CREDS = LoginCredentials(username="athlete", password="s3cret-pass")


def make_login(handler) -> TrainingPeaksLogin:
    return TrainingPeaksLogin(CREDS, transport=httpx.MockTransport(handler))


def form_of(request: httpx.Request) -> dict[str, str]:
    from urllib.parse import parse_qsl

    return dict(parse_qsl(request.content.decode()))


class TestLogin:
    async def test_success_returns_cookie(self):
        seen = {}

        def handler(request: httpx.Request) -> httpx.Response:
            if request.method == "GET":
                return httpx.Response(200, text=LOGIN_PAGE)
            seen.update(form_of(request))
            return httpx.Response(
                302,
                headers={
                    "Location": "https://app.trainingpeaks.com/",
                    "Set-Cookie": f"{COOKIE_NAME}=cookie-value-abc; Domain=.trainingpeaks.com; Path=/",
                },
            ) if request.url == LOGIN_URL else httpx.Response(200, text="app")

        result = await make_login(handler).login()

        assert result.is_success
        assert result.status == LoginStatus.SUCCESS
        assert result.cookie == "cookie-value-abc"
        assert seen["Username"] == "athlete"
        assert seen["Password"] == "s3cret-pass"
        assert seen["__RequestVerificationToken"] == "csrf-token-123"

    async def test_invalid_credentials(self):
        def handler(request: httpx.Request) -> httpx.Response:
            if request.method == "GET":
                return httpx.Response(200, text=LOGIN_PAGE)
            return httpx.Response(
                200,
                text='<span data_cy="invalid_credentials_message">'
                "The username or password you entered is incorrect.</span>",
            )

        result = await make_login(handler).login()

        assert result.status == LoginStatus.INVALID_CREDENTIALS
        assert result.cookie is None
        assert not result.is_success

    async def test_mfa_required(self):
        def handler(request: httpx.Request) -> httpx.Response:
            if request.method == "GET":
                return httpx.Response(200, text=LOGIN_PAGE)
            return httpx.Response(200, text="<p>Enter the verification code we sent you</p>")

        result = await make_login(handler).login()

        assert result.status == LoginStatus.MFA_REQUIRED
        assert "second factor" in result.message

    async def test_captcha_required(self):
        def handler(request: httpx.Request) -> httpx.Response:
            if request.method == "GET":
                return httpx.Response(200, text=LOGIN_PAGE)
            return httpx.Response(200, text="<p>Captcha verification failed</p>")

        result = await make_login(handler).login()

        assert result.status == LoginStatus.CAPTCHA_REQUIRED

    async def test_login_page_without_csrf_token(self):
        def handler(request: httpx.Request) -> httpx.Response:
            return httpx.Response(200, text="<html>maintenance</html>")

        result = await make_login(handler).login()

        assert result.status == LoginStatus.PAGE_CHANGED

    async def test_unknown_failure_response(self):
        def handler(request: httpx.Request) -> httpx.Response:
            if request.method == "GET":
                return httpx.Response(200, text=LOGIN_PAGE)
            return httpx.Response(500, text="boom")

        result = await make_login(handler).login()

        assert result.status == LoginStatus.PAGE_CHANGED
        assert "500" in result.message

    async def test_network_error(self):
        def handler(request: httpx.Request) -> httpx.Response:
            raise httpx.ConnectError("no route")

        result = await make_login(handler).login()

        assert result.status == LoginStatus.NETWORK_ERROR
        assert "ConnectError" in result.message

    async def test_timeout(self):
        def handler(request: httpx.Request) -> httpx.Response:
            raise httpx.ReadTimeout("slow")

        result = await make_login(handler).login()

        assert result.status == LoginStatus.NETWORK_ERROR
        assert "timed out" in result.message


class TestSecrets:
    def test_result_repr_hides_cookie(self):
        from tp_mcp.auth.login import LoginResult

        result = LoginResult(LoginStatus.SUCCESS, cookie="super-secret-cookie", message="Signed in.")
        assert "super-secret-cookie" not in repr(result)
        assert "present" in repr(result)

    def test_credentials_repr_hides_password(self):
        assert "s3cret-pass" not in repr(CREDS)
        assert "athlete" in repr(CREDS)

    async def test_failure_messages_never_contain_the_password(self):
        def handler(request: httpx.Request) -> httpx.Response:
            if request.method == "GET":
                return httpx.Response(200, text=LOGIN_PAGE)
            return httpx.Response(200, text="The username or password you entered is incorrect.")

        result = await make_login(handler).login()

        assert "s3cret-pass" not in result.message
        assert "s3cret-pass" not in repr(result)


class TestEnvironment:
    def test_credentials_from_env(self, monkeypatch):
        monkeypatch.setenv("TP_USERNAME", "  athlete ")
        monkeypatch.setenv("TP_PASSWORD", "pw")
        creds = credentials_from_env()
        assert creds is not None
        assert creds.username == "athlete"
        assert creds.password == "pw"

    def test_credentials_from_env_missing_password(self, monkeypatch):
        monkeypatch.setenv("TP_USERNAME", "athlete")
        monkeypatch.delenv("TP_PASSWORD", raising=False)
        assert credentials_from_env() is None

    def test_load_env_file_sets_values_without_overriding(self, tmp_path, monkeypatch):
        env_file = tmp_path / ".env"
        env_file.write_text(
            "# comment\n"
            "TP_USERNAME=from-file\n"
            "export TP_PASSWORD='quoted value'\n"
            'TP_MCP_PROFILE="feedback"\n'
            "\n"
            "not a pair\n"
        )
        monkeypatch.delenv("TP_USERNAME", raising=False)
        monkeypatch.delenv("TP_PASSWORD", raising=False)
        monkeypatch.setenv("TP_MCP_PROFILE", "full")  # already set: must win over the file

        assert load_env_file(env_file) is True

        import os

        assert os.environ["TP_USERNAME"] == "from-file"
        assert os.environ["TP_PASSWORD"] == "quoted value"
        assert os.environ["TP_MCP_PROFILE"] == "full"
        monkeypatch.delenv("TP_USERNAME", raising=False)
        monkeypatch.delenv("TP_PASSWORD", raising=False)

    def test_load_env_file_missing_returns_false(self, tmp_path):
        assert load_env_file(tmp_path / "nope.env") is False

    def test_load_env_file_uses_tp_env_file_variable(self, tmp_path, monkeypatch):
        env_file = tmp_path / "custom.env"
        env_file.write_text("TP_FROM_CUSTOM_FILE=yes\n")
        monkeypatch.setenv("TP_ENV_FILE", str(env_file))
        monkeypatch.delenv("TP_FROM_CUSTOM_FILE", raising=False)

        assert load_env_file() is True

        import os

        assert os.environ["TP_FROM_CUSTOM_FILE"] == "yes"
        monkeypatch.delenv("TP_FROM_CUSTOM_FILE", raising=False)
