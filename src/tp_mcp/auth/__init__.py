"""Authentication module for TrainingPeaks MCP Server."""

from tp_mcp.auth.encrypted import EncryptedCredentialStore
from tp_mcp.auth.keyring import CredentialResult, is_keyring_available
from tp_mcp.auth.login import (
    LoginCredentials,
    LoginResult,
    LoginStatus,
    TrainingPeaksLogin,
    credentials_from_env,
    load_env_file,
    login_with_env,
)
from tp_mcp.auth.session import login_and_store
from tp_mcp.auth.storage import (
    clear_credential,
    get_credential,
    get_storage_backend,
    set_session_cookie,
    store_credential,
)
from tp_mcp.auth.validator import AuthResult, AuthStatus, validate_auth, validate_auth_sync

__all__ = [
    "AuthResult",
    "AuthStatus",
    "CredentialResult",
    "EncryptedCredentialStore",
    "LoginCredentials",
    "LoginResult",
    "LoginStatus",
    "TrainingPeaksLogin",
    "clear_credential",
    "credentials_from_env",
    "get_credential",
    "get_storage_backend",
    "is_keyring_available",
    "load_env_file",
    "login_and_store",
    "login_with_env",
    "set_session_cookie",
    "store_credential",
    "validate_auth",
    "validate_auth_sync",
]
