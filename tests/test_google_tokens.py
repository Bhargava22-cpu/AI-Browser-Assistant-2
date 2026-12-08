from unittest.mock import Mock

import pytest

from app.services import google_auth


def test_missing_google_token_requires_connection(tmp_path):
    with pytest.raises(ValueError, match='Connection tab'):
        google_auth.load_credentials(['scope'], tmp_path / 'missing.json')


def test_expired_google_token_refreshes_without_launching_browser(tmp_path, monkeypatch):
    token = tmp_path / 'token.json'
    token.write_text('{}')
    creds = Mock(valid=False, refresh_token='refresh-token')
    creds.to_json.return_value = '{"refreshed": true}'
    monkeypatch.setattr(google_auth.Credentials, 'from_authorized_user_file', Mock(return_value=creds))
    assert google_auth.load_credentials(['scope'], token) is creds
    creds.refresh.assert_called_once()
    assert token.read_text() == '{"refreshed": true}'


def test_unrefreshable_google_token_requires_reconnection(tmp_path, monkeypatch):
    token = tmp_path / 'token.json'
    token.write_text('{}')
    creds = Mock(valid=False, refresh_token=None)
    monkeypatch.setattr(google_auth.Credentials, 'from_authorized_user_file', Mock(return_value=creds))
    with pytest.raises(ValueError, match='Reconnect'):
        google_auth.load_credentials(['scope'], token)
    creds.refresh.assert_not_called()
