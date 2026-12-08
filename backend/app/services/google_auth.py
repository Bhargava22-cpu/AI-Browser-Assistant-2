"""Load tokens created by the extension's Google connection flow."""
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials


def load_credentials(scopes: list[str], token_path: Path) -> Credentials:
    if not token_path.is_file():
        raise ValueError("Connect this Google service from the extension's Connection tab first")
    creds = Credentials.from_authorized_user_file(str(token_path), scopes)
    if creds.valid:
        return creds
    if not creds.refresh_token:
        raise ValueError("Reconnect this Google service from the extension's Connection tab")
    creds.refresh(Request())
    token_path.write_text(creds.to_json())
    return creds
