# Sibling Docs: brain-viewer/README.md | Decisions: brain-viewer/DECISIONS.md
"""PBKDF2 login against the planner user file. A missing file rejects every login."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import secrets
import threading
from collections.abc import Mapping
from pathlib import Path
from urllib.parse import urlsplit

try:
    from .clock import Clock
except ImportError:
    from clock import Clock

# Same constants as mcp-planner-server/manage_users.py lines 33-36.
PBKDF2_ALGORITHM = "sha256"
PBKDF2_ITERATIONS = 600_000
DEFAULT_USERS_PATH = Path.home() / ".config" / "opencode" / "planner-users.json"


def verify_password(password: str, salt_hex: str, expected_hash_hex: str) -> bool:
    """Return True when password matches the stored PBKDF2 hash. Bad hex returns False."""
    try:
        salt = bytes.fromhex(salt_hex)
        derived = hashlib.pbkdf2_hmac(
            PBKDF2_ALGORITHM, password.encode("utf-8"), salt, PBKDF2_ITERATIONS
        )
        return hmac.compare_digest(derived.hex(), expected_hash_hex)
    except (ValueError, TypeError):
        return False


def hash_session_token(raw_token: str) -> str:
    """SHA-256 hex of the cookie value. The database never stores the raw token."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def verify_csrf(expected: str, provided: str | None) -> bool:
    """Constant-time CSRF compare. A missing header fails."""
    if not expected or not provided:
        return False
    return hmac.compare_digest(expected, provided)


TOKEN_PREFIX = "bv_tok_"
VALID_TOKEN_SCOPES = frozenset({"read", "chat", "relay"})
_LOOPBACK_HOSTS = frozenset({"127.0.0.1", "::1", "localhost", "testclient"})
_FORWARD_HEADERS = (
    "x-forwarded-for",
    "x-forwarded-host",
    "x-forwarded-proto",
    "cf-connecting-ip",
    "forwarded",
    "x-real-ip",
)


def mint_api_token() -> tuple[str, str]:
    """Return a raw ``bv_tok_`` secret and its SHA-256 hash. Never persist the raw value."""
    raw = f"{TOKEN_PREFIX}{secrets.token_urlsafe(32)}"
    return raw, hash_session_token(raw)


def extract_bearer_token(auth_header: str | None) -> str | None:
    """Parse ``Authorization: Bearer <token>``. Reject missing, empty, or multi-part values."""
    if not auth_header or not isinstance(auth_header, str):
        return None
    parts = auth_header.strip().split()
    if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1]:
        return None
    return parts[1]


def is_loopback_direct_request(client_host: str | None, headers: Mapping[str, str]) -> bool:
    """Return True only for a direct loopback peer with no proxy-forwarding headers."""
    host = (client_host or "").strip().lower()
    if host not in _LOOPBACK_HOSTS:
        return False
    lowered = {str(key).lower() for key in headers.keys()}
    return not any(name in lowered for name in _FORWARD_HEADERS)


def _normalize_headers(headers: Mapping[str, str]) -> dict[str, str]:
    """Lowercase header names for case-insensitive CSRF checks."""
    return {str(key).lower(): str(value) for key, value in headers.items()}


def _default_port(scheme: str) -> int:
    """Return the default TCP port for http or https."""
    return 443 if scheme == "https" else 80


def check_same_origin_request(
    headers: Mapping[str, str], *, require_explicit_header: bool = False
) -> tuple[bool, str | None]:
    """Reject cross-origin or cross-site cookie mutations.

    When ``Origin`` is present it must match ``Host``. When ``Sec-Fetch-Site``
    is present it must be ``same-origin`` or ``none``. Token and relay cookie
    mutations also require ``X-Requested-With: brain-viewer``.
    """
    normalized = _normalize_headers(headers)
    origin = normalized.get("origin")
    host_header = normalized.get("host", "")
    if origin:
        parsed = urlsplit(origin)
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            return False, "cross-origin request rejected"
        origin_host = parsed.hostname.lower()
        origin_port = parsed.port or _default_port(parsed.scheme)
        host_name = host_header
        host_port: int | None = None
        if host_header.startswith("["):
            # Bracketed IPv6 Host values keep the port after the closing bracket.
            end = host_header.find("]")
            host_name = host_header[1:end] if end != -1 else host_header
            rest = host_header[end + 1 :] if end != -1 else ""
            if rest.startswith(":") and rest[1:].isdigit():
                host_port = int(rest[1:])
        elif host_header.count(":") == 1:
            host_name, port_text = host_header.rsplit(":", 1)
            if port_text.isdigit():
                host_port = int(port_text)
        host_name = host_name.lower()
        if host_port is None:
            # A Host header without an explicit port uses the Origin scheme default (80/443).
            host_port = _default_port(parsed.scheme)
        if origin_host != host_name or origin_port != host_port:
            return False, "cross-origin request rejected"
    fetch_site = normalized.get("sec-fetch-site")
    if fetch_site is not None and fetch_site.strip().lower() not in ("same-origin", "none"):
        return False, "cross-site request rejected"
    if require_explicit_header:
        requested_with = normalized.get("x-requested-with", "").strip().lower()
        if requested_with != "brain-viewer":
            return False, "missing X-Requested-With header"
    return True, None


class UserStore:
    """Read-only view of planner-users.json. Fail closed when auth is off or empty."""

    def __init__(self, config_path: Path) -> None:
        """Remember the JSON path and initialize the stat-keyed cache."""
        self.config_path = Path(config_path)
        self._lock = threading.Lock()
        self._cache_sig: tuple[int, int, int, int] | None = None
        self._cache_data: dict | None = None

    def load(self) -> dict:
        """Load the document using a stat-keyed cache; fail closed on missing or invalid JSON."""
        with self._lock:
            try:
                st = os.stat(self.config_path)
            except OSError:
                self._cache_sig = None
                self._cache_data = None
                return {"auth_enabled": False, "users": []}

            sig = (st.st_mtime_ns, st.st_ctime_ns, st.st_size, st.st_ino)
            if sig == self._cache_sig and self._cache_data is not None:
                return self._cache_data

            try:
                data = json.loads(self.config_path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                self._cache_sig = None
                self._cache_data = None
                return {"auth_enabled": False, "users": []}
            if not isinstance(data, dict):
                self._cache_sig = None
                self._cache_data = None
                return {"auth_enabled": False, "users": []}
            users = data.get("users")
            if not isinstance(users, list):
                users = []
            parsed = {"auth_enabled": bool(data.get("auth_enabled")), "users": users}
            self._cache_sig = sig
            self._cache_data = parsed
            return parsed

    def authenticate(self, username: str, password: str) -> dict | None:
        """Return the user record on a matching password. Otherwise return None."""
        data = self.load()
        # An internet-facing viewer never falls open when the file is absent or disabled.
        if not data.get("auth_enabled") or not data.get("users"):
            return None
        for user in data["users"]:
            if not isinstance(user, dict) or user.get("username") != username:
                continue
            if user.get("enabled") is False:
                return None
            if verify_password(
                password,
                str(user.get("password_salt") or ""),
                str(user.get("password_hash") or ""),
            ):
                return user
            return None
        return None

    def is_user_active(self, username: str) -> bool:
        """Return True only when auth_enabled is True and username exists and is enabled."""
        data = self.load()
        if not data.get("auth_enabled") or not data.get("users"):
            return False
        for user in data["users"]:
            if isinstance(user, dict) and user.get("username") == username:
                return user.get("enabled") is not False
        return False


class LoginRateLimiter:
    """Count failed logins per client IP and username inside a sliding window."""

    def __init__(
        self, clock: Clock, max_failures: int = 5, window_seconds: int = 300
    ) -> None:
        """max_failures is the last attempt that still reaches password verification."""
        self.clock = clock
        self.max_failures = max_failures
        self.window_ms = int(window_seconds) * 1000
        self._failures: dict[tuple[str, str], list[int]] = {}

    def _prune(self, key: tuple[str, str], now: int) -> list[int]:
        fresh = [
            stamp
            for stamp in self._failures.get(key, [])
            if now - stamp < self.window_ms
        ]
        self._failures[key] = fresh
        return fresh

    def check(self, client_ip: str, username: str) -> tuple[bool, int]:
        """Return (allowed, retry_after_seconds). The next failure after the cap is refused."""
        now = self.clock.now_epoch_ms()
        fresh = self._prune((client_ip, username), now)
        if len(fresh) >= self.max_failures:
            oldest = min(fresh)
            retry_ms = self.window_ms - (now - oldest)
            return False, max(1, (retry_ms + 999) // 1000)
        return True, 0

    def record_failure(self, client_ip: str, username: str) -> None:
        """Record one failed password check."""
        now = self.clock.now_epoch_ms()
        key = (client_ip, username)
        fresh = self._prune(key, now)
        fresh.append(now)
        self._failures[key] = fresh

    def clear(self, client_ip: str, username: str) -> None:
        """Drop the failure bucket after a successful login."""
        self._failures.pop((client_ip, username), None)
