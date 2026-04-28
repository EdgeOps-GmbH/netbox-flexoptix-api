"""
HTTP client for the Flexoptix REST API.

Centralises auth, token caching, persistent serial caching (FlexoptixSerial),
and typed exceptions. Used by template extensions, the events pipeline, and
the dashboard view so that retry/cache/error semantics are consistent.
"""

import logging
from html import unescape
from urllib.parse import quote

import requests
from django.core.cache import cache
from django.utils import timezone
from netbox.plugins import get_plugin_config

from .models import FlexoptixSerial

logger = logging.getLogger(__name__)

PLUGIN_NAME = "flexoptix_api"

TOKEN_CACHE_KEY = "flexoptix_api:token"
TOKEN_CACHE_TTL = 30 * 60  # seconds
HTTP_TIMEOUT = 5  # seconds


class FlexoptixError(Exception):
    """Base error for the Flexoptix client."""


class FlexoptixConfigError(FlexoptixError):
    """Plugin not configured (api_base/user/password missing)."""


class FlexoptixAuthError(FlexoptixError):
    """Authentication against the Flexoptix API failed."""


class FlexoptixNotFound(FlexoptixError):
    """Serial number unknown to Flexoptix."""


class FlexoptixConnectionError(FlexoptixError):
    """Network/transport-level failure."""


def _config():
    api_base = (get_plugin_config(PLUGIN_NAME, "api_base") or "").rstrip("/")
    api_user = get_plugin_config(PLUGIN_NAME, "api_user") or ""
    api_password = get_plugin_config(PLUGIN_NAME, "api_password") or ""
    if not api_base or not api_user or not api_password:
        raise FlexoptixConfigError(
            "flexoptix_api plugin not configured "
            "(api_base, api_user, api_password required)"
        )
    return api_base, api_user, api_password


def _post(url, **kwargs):
    try:
        return requests.post(url, timeout=HTTP_TIMEOUT, **kwargs)
    except requests.exceptions.ConnectionError as exc:
        raise FlexoptixConnectionError(f"connection failed: {exc}") from exc
    except requests.exceptions.Timeout as exc:
        raise FlexoptixConnectionError(f"timeout: {exc}") from exc
    except requests.exceptions.RequestException as exc:
        raise FlexoptixConnectionError(f"request failed: {exc}") from exc


def _get(url, **kwargs):
    try:
        return requests.get(url, timeout=HTTP_TIMEOUT, **kwargs)
    except requests.exceptions.ConnectionError as exc:
        raise FlexoptixConnectionError(f"connection failed: {exc}") from exc
    except requests.exceptions.Timeout as exc:
        raise FlexoptixConnectionError(f"timeout: {exc}") from exc
    except requests.exceptions.RequestException as exc:
        raise FlexoptixConnectionError(f"request failed: {exc}") from exc


def _authenticate(force_refresh=False):
    if not force_refresh:
        cached = cache.get(TOKEN_CACHE_KEY)
        if cached:
            return cached

    api_base, api_user, api_password = _config()
    resp = _post(
        f"{api_base}/integration/customer/token",
        json={"username": api_user, "password": api_password},
        headers={"Content-Type": "application/json", "Accept": "application/json"},
    )

    if resp.status_code == 401:
        raise FlexoptixAuthError("invalid credentials")
    if not resp.ok:
        raise FlexoptixError(f"auth HTTP {resp.status_code}")

    token = resp.json()
    if not isinstance(token, str) or not token:
        raise FlexoptixError("unexpected auth response format")

    cache.set(TOKEN_CACHE_KEY, token, TOKEN_CACHE_TTL)
    return token


def authenticate():
    """Public token-fetch (cached). Used by the dashboard."""
    return _authenticate()


def _fetch_serial_remote(serial):
    api_base, _, _ = _config()
    token = _authenticate()
    url = f"{api_base}/flexoptix/serial-number/{quote(serial, safe='')}"
    headers = {"Accept": "application/json", "Authorization": f"Bearer {token}"}

    resp = _get(url, headers=headers)
    if resp.status_code == 401:
        # token rejected — drop cache, retry once with a fresh token
        cache.delete(TOKEN_CACHE_KEY)
        token = _authenticate(force_refresh=True)
        headers["Authorization"] = f"Bearer {token}"
        resp = _get(url, headers=headers)

    if resp.status_code == 404:
        raise FlexoptixNotFound(serial)
    if resp.status_code == 401:
        raise FlexoptixAuthError("token rejected after refresh")
    if not resp.ok:
        raise FlexoptixError(f"HTTP {resp.status_code}")

    data = resp.json()
    if isinstance(data, list):
        item = data[0] if data else None
    elif isinstance(data, dict):
        item = data
    else:
        item = None

    if not item:
        raise FlexoptixNotFound(serial)
    return _unescape_strings(item)


def _unescape_strings(value):
    """Recursively HTML-unescape string values in a JSON-like structure."""
    if isinstance(value, str):
        return unescape(value)
    if isinstance(value, list):
        return [_unescape_strings(v) for v in value]
    if isinstance(value, dict):
        return {k: _unescape_strings(v) for k, v in value.items()}
    return value


def get_serial(serial, force_refresh=False):
    """
    Return the cached payload for a serial; fetch on miss or refresh.

    On API failure with an existing cache entry, returns stale data and
    records the error on the cache row. Raises only when there is no
    cache entry to fall back to.
    """
    cached = FlexoptixSerial.objects.filter(serial=serial).first()
    if cached and not force_refresh:
        return cached.payload

    try:
        payload = _fetch_serial_remote(serial)
    except FlexoptixError as exc:
        if cached:
            cached.last_error = str(exc)
            cached.save(update_fields=["last_error"])
            logger.warning(
                "flexoptix refresh failed for serial=%s, returning stale: %s",
                serial,
                exc,
            )
            return cached.payload
        raise

    obj, _ = FlexoptixSerial.objects.update_or_create(
        serial=serial,
        defaults={
            "payload": payload,
            "fetched_at": timezone.now(),
            "last_error": "",
        },
    )
    return obj.payload
