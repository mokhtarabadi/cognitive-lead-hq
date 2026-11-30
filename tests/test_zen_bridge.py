"""Regression tests for the zen-bridge failure contract (Task 442).

Why this file exists
--------------------
`zen-bridge/README.md` and ADR-005 state one invariant: every failure answers
with a parseable JSON error, never with a dropped socket. The Brain Bridge
reads that body to decide whether to retry or give up.

An upstream peer close (`http.client.RemoteDisconnected`) or a truncated HTTP
response (`http.client.IncompleteRead`) is not a `urllib.error.URLError`. Both
escaped the three `except` clauses in `ProxyHandler._proxy`, the handler died,
Python closed the socket with no status line, and the caller reported
"Server disconnected without sending a response".

Design notes
------------
* The module is loaded from its file path with `importlib` because the
  directory name `zen-bridge` contains a hyphen and is not importable.
* Importing the module does NOT bind a socket; binding happens only inside
  `main()`. The test therefore owns the listener and the kernel picks the port.
* The request is driven with `http.client.HTTPConnection`, not `urllib`, because
  `urllib` raises `HTTPError` on any 5xx and would hide the assertion.
* Only the module-level `OPENER` is replaced. The real handler, the real write
  path, the real status line and the real body are exercised.
"""

from __future__ import annotations

import http.client
import importlib.util
import json
import sys
import threading
import urllib.error
from pathlib import Path
from types import SimpleNamespace

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
PROXY_PATH = REPO_ROOT / "zen-bridge" / "proxy.py"


def _load_proxy_module():
    """Load zen-bridge/proxy.py as a module without importing a package."""
    if not PROXY_PATH.is_file():
        pytest.skip(f"zen-bridge proxy not present at {PROXY_PATH}")
    spec = importlib.util.spec_from_file_location(
        "zen_bridge_proxy_under_test", PROXY_PATH
    )
    module = importlib.util.module_from_spec(spec)
    # Register before exec so module-level introspection finds itself.
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def zb_module():
    """The proxy module under test, loaded once per test module."""
    return _load_proxy_module()


@pytest.fixture
def zb_bridge_server(zb_module):
    """Serve the real handler on an ephemeral loopback port for one test."""
    server = zb_module.ThreadingProxy(("127.0.0.1", 0), zb_module.ProxyHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield server.server_address[0], server.server_address[1]
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def _post(bridge_endpoint, path="/v1/responses"):
    """POST a small JSON body and return (status, headers, raw body)."""
    host, port = bridge_endpoint
    conn = http.client.HTTPConnection(host, port, timeout=10)
    try:
        body = json.dumps({"model": "test-model", "input": "ping"}).encode()
        conn.request(
            "POST",
            path,
            body=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer test-key",
            },
        )
        response = conn.getresponse()
        return response.status, dict(response.getheaders()), response.read()
    finally:
        conn.close()


class _RaisingOpener:
    """Opener stand-in whose open() raises the supplied exception."""

    def __init__(self, exc):
        self._exc = exc

    def open(self, request, timeout=None):
        raise self._exc


class _TruncatedContext:
    """Context manager whose response object fails on read()."""

    def __init__(self, exc):
        self._exc = exc

    def __enter__(self):
        def _raise_read():
            raise self._exc

        # status/headers are never reached because read() fails first, but the
        # shapes are supplied so the double stays honest if the order changes.
        return SimpleNamespace(read=_raise_read, status=200, headers={})

    def __exit__(self, *exc_info):
        return False


class _TruncatedStream:
    """Opener stand-in returning a response that dies mid-body."""

    def __init__(self, exc):
        self._exc = exc

    def open(self, request, timeout=None):
        return _TruncatedContext(self._exc)


def test_remote_disconnected_answers_502_json(zb_module, zb_bridge_server, monkeypatch):
    """A peer close at OPENER.open must answer 502 BadGatewayError JSON."""
    exc = http.client.RemoteDisconnected(
        "Remote end closed connection without response"
    )
    monkeypatch.setattr(zb_module, "OPENER", _RaisingOpener(exc))

    status, headers, body = _post(zb_bridge_server)

    assert status == 502, f"expected 502, got {status}: {body!r}"
    assert headers.get("Content-Type") == "application/json"
    payload = json.loads(body)
    assert payload["error"] == "BadGatewayError"
    assert "Remote end closed" in payload["message"]
    assert int(headers["Content-Length"]) == len(body)
    assert headers.get("Connection") == "close"


def test_truncated_upstream_read_answers_502_json(
    zb_module, zb_bridge_server, monkeypatch
):
    """A truncated body at resp.read() must answer 502, not drop the socket."""
    exc = http.client.IncompleteRead(b'{"partial":', 42)
    monkeypatch.setattr(zb_module, "OPENER", _TruncatedStream(exc))

    status, headers, body = _post(zb_bridge_server)

    assert status == 502, f"expected 502, got {status}: {body!r}"
    assert json.loads(body)["error"] == "BadGatewayError"


def test_timeout_still_answers_504(zb_module, zb_bridge_server, monkeypatch):
    """Classification guard: a timeout must stay 504 and never become 502.

    TimeoutError is an OSError subclass. If a future edit puts a broader clause
    ahead of the timeout clause, this test fails instead of production silently
    reporting a stall as a gateway error.
    """
    monkeypatch.setattr(
        zb_module, "OPENER", _RaisingOpener(TimeoutError("read timed out"))
    )

    status, headers, body = _post(zb_bridge_server)

    assert status == 504, f"expected 504, got {status}: {body!r}"
    assert json.loads(body)["error"] == "GatewayTimeout"


def test_urlerror_still_answers_502(zb_module, zb_bridge_server, monkeypatch):
    """Classification guard: an unreachable upstream stays 502 BadGatewayError."""
    exc = urllib.error.URLError(ConnectionRefusedError(111, "Connection refused"))
    monkeypatch.setattr(zb_module, "OPENER", _RaisingOpener(exc))

    status, headers, body = _post(zb_bridge_server)

    assert status == 502, f"expected 502, got {status}: {body!r}"
    assert json.loads(body)["error"] == "BadGatewayError"


def test_malformed_status_line_answers_502_json(
    zb_module, zb_bridge_server, monkeypatch
):
    """A non-HTTP status line must answer 502, not kill the handler.

    `http.client.BadStatusLine` derives from `HTTPException` and not from
    `OSError`, so this test proves the protocol-error half of the new tuple
    clause rather than the peer-close half already covered above.
    """
    exc = http.client.BadStatusLine("SSH-2.0-OpenSSH_9.6")
    monkeypatch.setattr(zb_module, "OPENER", _RaisingOpener(exc))

    status, headers, body = _post(zb_bridge_server)

    assert status == 502, f"expected 502, got {status}: {body!r}"
    assert json.loads(body)["error"] == "BadGatewayError"


def test_oserror_backstop_keeps_json_parseable(
    zb_module, zb_bridge_server, monkeypatch
):
    """The broadest clause must never emit JSON that a client cannot parse.

    Exception text is arbitrary. A backslash produced an invalid JSON escape
    (`\\c` from a certificate path is not a legal escape) and a newline is a raw
    control character inside a JSON string. Both made `json.loads` raise, which
    turned a clean 502 back into the unparseable failure this task exists to
    remove.
    """
    exc = OSError(r"handshake failed: C:\certs\local.pem" + "\nsecond line")
    monkeypatch.setattr(zb_module, "OPENER", _RaisingOpener(exc))

    status, headers, body = _post(zb_bridge_server)

    assert status == 502, f"expected 502, got {status}: {body!r}"
    payload = json.loads(body)  # must not raise
    assert payload["error"] == "BadGatewayError"
    assert "C:\\certs\\local.pem" in payload["message"]
    assert "second line" in payload["message"]
