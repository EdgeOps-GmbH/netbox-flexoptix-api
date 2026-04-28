"""
Smoketests for flexoptix_api.client.

These tests assume the NetBox test environment is set up; they exercise the
HTTP boundary by mocking `requests` and the cache backend by using Django's
local-memory cache.
"""

from unittest.mock import MagicMock, patch

import pytest
import requests

from flexoptix_api import client


@pytest.fixture(autouse=True)
def _reset_cache():
    from django.core.cache import cache

    cache.delete(client.TOKEN_CACHE_KEY)
    yield
    cache.delete(client.TOKEN_CACHE_KEY)


@pytest.fixture
def configured(settings):
    settings.PLUGINS_CONFIG = {
        "flexoptix_api": {
            "api_base": "https://example.test/rest/V1",
            "api_user": "user",
            "api_password": "pw",
        }
    }


def _mock_response(status=200, json_data=None):
    resp = MagicMock(spec=requests.Response)
    resp.status_code = status
    resp.ok = 200 <= status < 300
    resp.json.return_value = json_data
    return resp


def test_authenticate_missing_config(settings):
    settings.PLUGINS_CONFIG = {"flexoptix_api": {}}
    with pytest.raises(client.FlexoptixConfigError):
        client.authenticate()


def test_authenticate_invalid_credentials(configured):
    with patch("flexoptix_api.client.requests.post", return_value=_mock_response(status=401)):
        with pytest.raises(client.FlexoptixAuthError):
            client.authenticate()


def test_authenticate_caches_token(configured):
    with patch(
        "flexoptix_api.client.requests.post",
        return_value=_mock_response(json_data="tok-abc"),
    ) as mock_post:
        assert client.authenticate() == "tok-abc"
        assert client.authenticate() == "tok-abc"
        assert mock_post.call_count == 1


def test_get_serial_url_quotes_serial(configured, db):
    payload = {"serial_number": "X/Y", "product": {"name": "p"}}
    with (
        patch(
            "flexoptix_api.client.requests.post",
            return_value=_mock_response(json_data="tok"),
        ),
        patch(
            "flexoptix_api.client.requests.get",
            return_value=_mock_response(json_data=payload),
        ) as mock_get,
    ):
        client.get_serial("X/Y", force_refresh=True)
        called_url = mock_get.call_args[0][0]
        assert "X%2FY" in called_url
        assert "/X/Y" not in called_url


def test_get_serial_returns_stale_on_failure(configured, db):
    from flexoptix_api.models import FlexoptixSerial

    FlexoptixSerial.objects.create(serial="S1", payload={"cached": True})

    with patch(
        "flexoptix_api.client.requests.post",
        side_effect=requests.exceptions.ConnectionError("boom"),
    ):
        result = client.get_serial("S1", force_refresh=True)
    assert result == {"cached": True}
    obj = FlexoptixSerial.objects.get(serial="S1")
    assert "boom" in obj.last_error


def test_get_serial_404_raises(configured, db):
    with (
        patch(
            "flexoptix_api.client.requests.post",
            return_value=_mock_response(json_data="tok"),
        ),
        patch(
            "flexoptix_api.client.requests.get",
            return_value=_mock_response(status=404),
        ),
    ):
        with pytest.raises(client.FlexoptixNotFound):
            client.get_serial("MISSING", force_refresh=True)
