"""HTTP client for the PriceBell API (standard library only)."""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request

from agent.secret_scope import get_secret

BASE_URL = "https://www.pricebell.dev/api/v1"
KEY_ENV = "PRICEBELL_API_KEY"
USER_AGENT = "hermes-plugin-pricebell/1.0.0"
TIMEOUT_SECONDS = 60


class ApiError(Exception):
    """A failed call, with a message that can go back to the model."""


class _SameOriginRedirects(urllib.request.HTTPRedirectHandler):
    """Follow a redirect only on BASE_URL's scheme and host, so the API key never leaves it."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target, base = urllib.parse.urlsplit(newurl), urllib.parse.urlsplit(BASE_URL)
        if (target.scheme, target.netloc) != (base.scheme, base.netloc):
            raise ApiError("the API redirected to another address; the request was not followed")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_OPENER = urllib.request.build_opener(_SameOriginRedirects)


def api_key():
    return (get_secret(KEY_ENV) or "").strip()


def _error_message(body, status):
    # Errors arrive as {"error": "message"} or {"error": {"code": "...", "message": "..."}}.
    try:
        error = json.loads(body).get("error")
    except (ValueError, AttributeError):
        error = None
    if isinstance(error, dict):
        error = error.get("message")
    return error if isinstance(error, str) and error else f"request returned HTTP {status}"


def _query_value(value):
    return ("true" if value else "false") if isinstance(value, bool) else value


def request(method, path, params=None, body=None):
    """Call an endpoint and return the decoded JSON body. Raises ApiError."""
    key = api_key()
    if not key:
        raise ApiError(f"set {KEY_ENV} through hermes tools or the plugin settings")
    query = {k: _query_value(v) for k, v in (params or {}).items() if v is not None and v != ""}
    url = BASE_URL + path + ("?" + urllib.parse.urlencode(query) if query else "")
    headers = {"Accept": "application/json", "User-Agent": USER_AGENT}
    headers["Authorization"] = f"Bearer {key}"
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with _OPENER.open(req, timeout=TIMEOUT_SECONDS) as response:
            raw = response.read()
    except urllib.error.HTTPError as exc:
        raise ApiError(_error_message(exc.read(), exc.code)) from None
    except (urllib.error.URLError, TimeoutError):
        raise ApiError("could not reach the API") from None
    try:
        return json.loads(raw) if raw else {}
    except ValueError:
        raise ApiError("the API returned a response that is not JSON") from None


def get(path, params=None):
    """GET a JSON endpoint and return the decoded body. Raises ApiError."""
    return request("GET", path, params)
