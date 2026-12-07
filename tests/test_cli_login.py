"""Tests for the `tp-mcp login` command."""

from unittest.mock import AsyncMock, MagicMock, patch

from tp_mcp import cli
from tp_mcp.auth import AuthResult, AuthStatus
from tp_mcp.auth.keyring import CredentialResult
from tp_mcp.auth.login import LoginResult, LoginStatus


def _login_class(result: LoginResult) -> MagicMock:
    instance = MagicMock()
    instance.login = AsyncMock(return_value=result)
    return MagicMock(return_value=instance)


class TestCmdLogin:
    def test_success_stores_the_cookie(self, monkeypatch, capsys):
        monkeypatch.setenv("TP_USERNAME", "athlete")
        monkeypatch.setenv("TP_PASSWORD", "s3cret-pass")
        ok = LoginResult(LoginStatus.SUCCESS, cookie="cookie-abc")
        valid = AuthResult(status=AuthStatus.VALID, athlete_id=1, email="a@example.com")

        with patch.object(cli, "TrainingPeaksLogin", _login_class(ok)), \
                patch.object(cli, "validate_auth_sync", return_value=valid), \
                patch.object(cli, "store_credential", return_value=CredentialResult(True, "ok")) as store:
            code = cli.cmd_login()

        out = capsys.readouterr().out
        assert code == 0
        store.assert_called_once_with("cookie-abc")
        assert "a@example.com" in out
        assert "s3cret-pass" not in out
        assert "cookie-abc" not in out

    def test_rejected_credentials_exit_nonzero(self, monkeypatch, capsys):
        monkeypatch.setenv("TP_USERNAME", "athlete")
        monkeypatch.setenv("TP_PASSWORD", "wrong")
        bad = LoginResult(LoginStatus.INVALID_CREDENTIALS, message="TrainingPeaks rejected the username or password.")

        with patch.object(cli, "TrainingPeaksLogin", _login_class(bad)), \
                patch.object(cli, "store_credential") as store:
            code = cli.cmd_login()

        assert code == 1
        assert "rejected" in capsys.readouterr().out
        store.assert_not_called()

    def test_prompts_when_environment_is_empty(self, monkeypatch):
        monkeypatch.delenv("TP_USERNAME", raising=False)
        monkeypatch.delenv("TP_PASSWORD", raising=False)
        ok = LoginResult(LoginStatus.SUCCESS, cookie="cookie-abc")
        valid = AuthResult(status=AuthStatus.VALID, athlete_id=1, email="a@example.com")
        login_cls = _login_class(ok)

        with patch("builtins.input", return_value="typed-user"), \
                patch("getpass.getpass", return_value="typed-pass"), \
                patch.object(cli, "TrainingPeaksLogin", login_cls), \
                patch.object(cli, "validate_auth_sync", return_value=valid), \
                patch.object(cli, "store_credential", return_value=CredentialResult(True, "ok")):
            code = cli.cmd_login()

        assert code == 0
        creds = login_cls.call_args.args[0]
        assert creds.username == "typed-user"
        assert creds.password == "typed-pass"

    def test_help_lists_login(self, capsys):
        cli.cmd_help()
        assert "login" in capsys.readouterr().out
