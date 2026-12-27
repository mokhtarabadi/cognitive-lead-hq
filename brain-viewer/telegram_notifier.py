# Sibling Docs: brain-viewer/README.md | Decisions: brain-viewer/DECISIONS.md
"""Opt-in privacy-safe Telegram Bot API Human-Gate notifier for brain-viewer.

Sends compact HTML notifications (project slug + gate label only; zero raw
prompts, diffs, code, or secrets) with per-(session_id, gate_kind) cooldown
throttling. Uses a least-privilege Bot API token from env rather than
personal/work Telethon user session credentials.
"""

from __future__ import annotations

import html
import os
from typing import Any, Awaitable, Callable, Mapping, Protocol

import httpx

from clock import Clock, SystemClock

DEFAULT_TELEGRAM_API_BASE = "https://api.telegram.org"
DEFAULT_COOLDOWN_S = 30.0
DEFAULT_TIMEOUT_S = 8.0
MAX_GATE_HTML_CHARS = 512

HttpPostFn = Callable[[str, dict[str, Any], float], Awaitable[tuple[int, str]]]


class TelegramNotifierPort(Protocol):
    """Outbound async port for opt-in Human-Gate Telegram alerts."""

    async def notify_gate(
        self,
        *,
        session_id: str,
        project_slug: str,
        gate_kind: str,
        gate_label: str,
    ) -> dict[str, Any]:
        """Send one privacy-safe gate notification and return delivery metadata."""
        ...


def _escape_capped(raw: str, max_escaped: int) -> str:
    """HTML-escape ``raw`` without exceeding ``max_escaped`` or splitting entities."""
    out: list[str] = []
    used = 0
    for ch in raw:
        piece = html.escape(ch, quote=False)
        if used + len(piece) > max_escaped:
            break
        out.append(piece)
        used += len(piece)
    return "".join(out)


def format_gate_html(project_slug: str, gate_label: str) -> str:
    """Format a privacy-safe Telegram HTML ping compliant with telegram-suite rules.

    Escapes ``&``, ``<``, ``>``, replaces U+200C ZWNJ with normal space, and
    bounds escaped fields before wrapping in HTML tags so tags and entities are
    never truncated while staying well under 512 chars.
    """
    raw_slug = (project_slug or "brain-chat").replace("\u200c", " ").strip()[:64]
    raw_label = (gate_label or "Action required").replace("\u200c", " ").strip()[:160]
    safe_slug = _escape_capped(raw_slug, 120)
    safe_label = _escape_capped(raw_label, 240)
    return (
        f"<b>[Brain Relay]</b> <code>{safe_slug}</code>\n"
        f"Gate: <b>{safe_label}</b>\n"
        "Open Brain ACP Chat to review and respond."
    )


async def _default_http_post(
    url: str, payload: dict[str, Any], timeout_s: float
) -> tuple[int, str]:
    """POST one JSON payload to the Telegram Bot API with a bounded timeout."""
    async with httpx.AsyncClient(timeout=timeout_s) as client:
        resp = await client.post(url, json=payload)
        return int(resp.status_code), (resp.text or "")[:240]


def _redact_token(text: str, token: str) -> str:
    """Strip the raw Bot API token from any error string."""
    if not token or not text:
        return text
    return text.replace(token, "[REDACTED_BOT_TOKEN]")


class BotApiTelegramNotifier:
    """Least-privilege Telegram Bot API Human-Gate notifier with cooldown dedup."""

    def __init__(
        self,
        *,
        clock: Clock | None = None,
        env: Mapping[str, str] | None = None,
        cooldown_s: float = DEFAULT_COOLDOWN_S,
        timeout_s: float = DEFAULT_TIMEOUT_S,
        api_base: str = DEFAULT_TELEGRAM_API_BASE,
        http_post: HttpPostFn | None = None,
    ) -> None:
        """Wire clock, env snapshot, cooldown, timeout, and injectable HTTP post."""
        self._clock = clock or SystemClock()
        self._env = env
        self._cooldown_ms = max(int(cooldown_s * 1000), 0)
        self._timeout_s = max(float(timeout_s), 0.1)
        self._api_base = (api_base or DEFAULT_TELEGRAM_API_BASE).rstrip("/")
        self._http_post = http_post or _default_http_post
        self._last_sent_ms: dict[tuple[str, str], int] = {}

    def _read_config(self) -> tuple[str, str, int | None]:
        """Read Bot API token, chat_id, and optional integer thread_id from env."""
        environ = os.environ if self._env is None else self._env
        token = (
            environ.get("BRAIN_VIEWER_TELEGRAM_BOT_TOKEN")
            or environ.get("TELEGRAM_BOT_TOKEN")
            or ""
        ).strip()
        chat_id = (
            environ.get("BRAIN_VIEWER_TELEGRAM_CHAT_ID")
            or environ.get("TELEGRAM_CHAT_ID")
            or ""
        ).strip()
        raw_thread = (
            environ.get("BRAIN_VIEWER_TELEGRAM_THREAD_ID")
            or environ.get("TELEGRAM_THREAD_ID")
            or ""
        ).strip()
        thread_id: int | None = None
        if raw_thread:
            try:
                parsed = int(raw_thread)
                if parsed > 0:
                    thread_id = parsed
            except ValueError:
                thread_id = None
        return token, chat_id, thread_id

    async def notify_gate(
        self,
        *,
        session_id: str,
        project_slug: str,
        gate_kind: str,
        gate_label: str,
    ) -> dict[str, Any]:
        """Send one HTML gate notification when configured and outside cooldown."""
        token, chat_id, thread_id = self._read_config()
        if not token or not chat_id:
            return {"sent": False, "reason": "telegram_unconfigured"}

        key = (str(session_id or ""), str(gate_kind or "HUMAN_GATE"))
        now_ms = self._clock.now_epoch_ms()
        last_ms = self._last_sent_ms.get(key)
        if last_ms is not None and now_ms - last_ms < self._cooldown_ms:
            return {"sent": False, "reason": "cooldown_active"}

        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "text": format_gate_html(project_slug, gate_label),
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        }
        if thread_id is not None:
            payload["message_thread_id"] = thread_id

        url = f"{self._api_base}/bot{token}/sendMessage"
        # Stamp cooldown before the network call so a slow retry cannot double-send.
        self._last_sent_ms[key] = now_ms
        try:
            status, body = await self._http_post(url, payload, self._timeout_s)
        except Exception as exc:  # noqa: BLE001
            return {
                "sent": False,
                "reason": _redact_token(f"telegram request failed: {exc}", token),
            }
        if 200 <= status < 300:
            return {"sent": True, "status": status}
        return {
            "sent": False,
            "status": status,
            "reason": _redact_token(f"telegram HTTP {status}: {body}", token),
        }
