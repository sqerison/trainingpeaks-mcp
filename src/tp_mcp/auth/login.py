"""Username/password login for TrainingPeaks.

TrainingPeaks has no public API for individual accounts; the web app authenticates with a
session cookie (``Production_tpAuth``). This module signs in the same way the login page does
(HTML form + CSRF token) and returns that cookie, so the server can keep itself authenticated
without a browser. It uses only ``httpx`` and works the same on Linux, macOS, Windows and Docker.

SECURITY NOTES:
- Credentials and the cookie are never included in messages, logs or ``repr`` output.
- The form is posted to the HARDCODED login URL below; it cannot be redirected by parameters.
"""

import os
import re
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

import httpx

LOGIN_URL = "https://home.trainingpeaks.com/login"
COOKIE_NAME = "Production_tpAuth"
LOGIN_TIMEOUT = 30.0
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/605.1.15 "
    "(KHTML, like Gecko) Safari/605.1.15"
)

USERNAME_ENV_VAR = "TP_USERNAME"
PASSWORD_ENV_VAR = "TP_PASSWORD"
ENV_FILE_ENV_VAR = "TP_ENV_FILE"

_CSRF_RE = re.compile(r'name="__RequestVerificationToken"[^>]*value="([^"]+)"')
_INVALID_RE = re.compile(r"username or password you entered is incorrect|invalid_credentials", re.I)
_MFA_RE = re.compile(r"SelectedMfaMethod\"[^>]*value=\"[^\"]|verification code|two[- ]factor|mfa-code", re.I)
_CAPTCHA_RE = re.compile(r"captcha[^<]{0,80}(failed|required|invalid)|are you a robot", re.I)


class LoginStatus(Enum):
    """Outcome of a login attempt."""

    SUCCESS = "success"
    INVALID_CREDENTIALS = "invalid_credentials"
    MFA_REQUIRED = "mfa_required"
    CAPTCHA_REQUIRED = "captcha_required"
    PAGE_CHANGED = "page_changed"
    NETWORK_ERROR = "network_error"
    NO_CREDENTIALS = "no_credentials"


@dataclass
class LoginResult:
    """Result of a login attempt.

    SECURITY: the cookie lives in ``cookie`` only; ``message`` never contains it.
    """

    status: LoginStatus
    cookie: str | None = field(default=None, repr=False)
    message: str = ""

    @property
    def is_success(self) -> bool:
        """True when a session cookie was obtained."""
        return self.status == LoginStatus.SUCCESS

    def __repr__(self) -> str:
        """Safe repr that never exposes the cookie value."""
        cookie_status = "present" if self.cookie else "None"
        return f"LoginResult(status={self.status.value}, cookie=<{cookie_status}>, message={self.message!r})"


@dataclass(frozen=True)
class LoginCredentials:
    """Username and password; the password is hidden from ``repr``."""

    username: str
    password: str = field(repr=False)


def load_env_file(path: str | os.PathLike[str] | None = None) -> bool:
    """Load ``KEY=VALUE`` lines from a ``.env`` file into ``os.environ``.

    Variables that are already set are never overwritten. Without ``path`` the file named by
    ``TP_ENV_FILE`` is used, else ``.env`` in the current directory.

    Returns:
        True if a file was read.
    """
    target = Path(path) if path else Path(os.environ.get(ENV_FILE_ENV_VAR) or ".env")
    if not target.is_file():
        return False
    for raw in target.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip().removeprefix("export ").strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if key and key not in os.environ:
            os.environ[key] = value
    return True


def credentials_from_env() -> LoginCredentials | None:
    """Read ``TP_USERNAME`` / ``TP_PASSWORD`` from the environment (after any ``.env`` load)."""
    username = os.environ.get(USERNAME_ENV_VAR, "").strip()
    password = os.environ.get(PASSWORD_ENV_VAR, "")
    if username and password:
        return LoginCredentials(username=username, password=password)
    return None


class TrainingPeaksLogin:
    """Signs in to TrainingPeaks with a username and password.

    Args:
        credentials: Username and password.
        transport: Optional ``httpx`` transport (used by tests to avoid real network calls).
        timeout: Request timeout in seconds.
    """

    def __init__(
        self,
        credentials: LoginCredentials,
        *,
        transport: httpx.AsyncBaseTransport | None = None,
        timeout: float = LOGIN_TIMEOUT,
    ):
        self._credentials = credentials
        self._transport = transport
        self._timeout = timeout

    async def login(self) -> LoginResult:
        """Run the login form flow and return the session cookie.

        Returns:
            LoginResult; ``cookie`` is set only when ``status`` is SUCCESS.
        """
        try:
            async with httpx.AsyncClient(
                headers={"User-Agent": USER_AGENT},
                follow_redirects=True,
                timeout=self._timeout,
                transport=self._transport,
            ) as client:
                page = await client.get(LOGIN_URL)
                csrf = _CSRF_RE.search(page.text)
                if page.status_code != 200 or not csrf:
                    return LoginResult(
                        LoginStatus.PAGE_CHANGED,
                        message="The TrainingPeaks login page has an unexpected format.",
                    )

                response = await client.post(
                    LOGIN_URL,
                    data={
                        "__RequestVerificationToken": csrf.group(1),
                        "CaptchaHidden": "true",
                        "CaptchaToken": "",
                        "Username": self._credentials.username,
                        "Password": self._credentials.password,
                    },
                )

                cookie = next(
                    (c.value for c in client.cookies.jar if c.name == COOKIE_NAME and c.value),
                    None,
                )
                if cookie:
                    return LoginResult(LoginStatus.SUCCESS, cookie=cookie, message="Signed in.")

                return self._classify_failure(response)
        except httpx.TimeoutException:
            return LoginResult(LoginStatus.NETWORK_ERROR, message="Login request timed out.")
        except httpx.RequestError as e:
            return LoginResult(
                LoginStatus.NETWORK_ERROR,
                message=f"Network error during login: {type(e).__name__}",
            )

    @staticmethod
    def _classify_failure(response: httpx.Response) -> LoginResult:
        """Map a response without a session cookie to a specific failure."""
        text = response.text
        if _INVALID_RE.search(text):
            return LoginResult(
                LoginStatus.INVALID_CREDENTIALS,
                message="TrainingPeaks rejected the username or password.",
            )
        if _MFA_RE.search(text):
            return LoginResult(
                LoginStatus.MFA_REQUIRED,
                message=(
                    "This account asks for a second factor (MFA), which password login does not "
                    "handle. Use 'tp-mcp auth' with a browser cookie, or disable MFA."
                ),
            )
        if _CAPTCHA_RE.search(text):
            return LoginResult(
                LoginStatus.CAPTCHA_REQUIRED,
                message="TrainingPeaks asked for a captcha. Sign in once in a browser, then retry.",
            )
        return LoginResult(
            LoginStatus.PAGE_CHANGED,
            message=f"No session cookie and an unrecognised response (HTTP {response.status_code}).",
        )


async def login_with_env() -> LoginResult:
    """Log in with ``TP_USERNAME`` / ``TP_PASSWORD`` (loading ``.env`` first when present)."""
    load_env_file()
    credentials = credentials_from_env()
    if credentials is None:
        return LoginResult(
            LoginStatus.NO_CREDENTIALS,
            message=f"Set {USERNAME_ENV_VAR} and {PASSWORD_ENV_VAR} (environment or .env file).",
        )
    return await TrainingPeaksLogin(credentials).login()
