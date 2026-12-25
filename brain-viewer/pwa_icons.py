# Sibling Docs: brain-viewer/README.md | Decisions: brain-viewer/DECISIONS.md
"""Pure-stdlib Graphite Desk PWA manifest and icon generator for Brain ACP Chat.

Generates deterministic SVG and RGBA PNG icons (180, 192, 512, and maskable
512 with a 20% safe-zone inset) using only Python stdlib (``functools``,
``json``, ``struct``, ``zlib``) — zero Pillow dependency and zero committed
binary image assets.
"""

from __future__ import annotations

import functools
import json
import struct
import zlib

# Graphite Desk dark palette tokens (aligned with DESIGN.md).
_BG = (0x0B, 0x0E, 0x14, 0xFF)
_SURFACE = (0x14, 0x1A, 0x23, 0xFF)
_BORDER = (0x26, 0x31, 0x41, 0xFF)
_ACCENT = (0x5E, 0xEA, 0xD4, 0xFF)
_INFO = (0x7D, 0xD3, 0xFC, 0xFF)
_TEXT = (0xE6, 0xEB, 0xF2, 0xFF)
_TRANSPARENT = (0, 0, 0, 0)

BRAIN_MANIFEST_DICT: dict[str, object] = {
    "id": "/?app=brain-acp-chat",
    "name": "Brain ACP Chat",
    "short_name": "Brain Chat",
    "description": "Cognitive Lead zero-tool ACP Brain chat workbench",
    "start_url": "/",
    "scope": "/",
    "display": "standalone",
    "background_color": "#0b0e14",
    "theme_color": "#0b0e14",
    "icons": [
        {
            "src": "/icon-192.png",
            "sizes": "192x192",
            "type": "image/png",
            "purpose": "any",
        },
        {
            "src": "/icon-512.png",
            "sizes": "512x512",
            "type": "image/png",
            "purpose": "any",
        },
        {
            "src": "/icon-maskable-512.png",
            "sizes": "512x512",
            "type": "image/png",
            "purpose": "maskable",
        },
        {
            "src": "/icon.svg",
            "sizes": "any",
            "type": "image/svg+xml",
            "purpose": "any",
        },
    ],
}


def build_brain_manifest_bytes() -> bytes:
    """Return the canonical UTF-8 Web App Manifest JSON for Brain ACP Chat."""
    return json.dumps(BRAIN_MANIFEST_DICT, separators=(",", ":")).encode("utf-8")


def build_brain_svg_icon() -> bytes:
    """Return the scalable Graphite Desk Brain ACP Chat SVG icon (no scripts)."""
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
        '<rect x="2" y="2" width="60" height="60" rx="14" fill="#0b0e14" stroke="#263141" stroke-width="3"/>'
        '<rect x="10" y="12" width="44" height="32" rx="9" fill="#141a23" stroke="#5eead4" stroke-width="2.5"/>'
        '<path d="M22 44 L18 53 L30 44" fill="#141a23" stroke="#5eead4" stroke-width="2.5" stroke-linejoin="round"/>'
        '<path d="M32 19 L34.8 26.2 L42 29 L34.8 31.8 L32 39 L29.2 31.8 L22 29 L29.2 26.2 Z" fill="#5eead4"/>'
        '<circle cx="19" cy="21" r="2.2" fill="#e6ebf2"/>'
        '<circle cx="45" cy="21" r="2.2" fill="#7dd3fc"/>'
        '<circle cx="45" cy="36" r="2" fill="#e6ebf2"/>'
        "</svg>"
    )
    return svg.encode("utf-8")


def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)


def _in_round_rect(x: float, y: float, x0: float, y0: float, x1: float, y1: float, r: float) -> bool:
    if x < x0 or x > x1 or y < y0 or y > y1:
        return False
    cx = max(x0 + r, min(x, x1 - r))
    cy = max(y0 + r, min(y, y1 - r))
    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r


def _in_circle(x: float, y: float, cx: float, cy: float, r: float) -> bool:
    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r


def _in_spark(x: float, y: float, cx: float, cy: float, outer: float, inner: float) -> bool:
    """Return True inside a 4-point diamond/star spark centered at (cx, cy)."""
    dx = abs(x - cx)
    dy = abs(y - cy)
    if dx > outer or dy > outer:
        return False
    # Concave astroid-like approximation for crisp pixel rendering.
    return (dx / outer) ** 0.55 + (dy / outer) ** 0.55 <= 1.0 or (dx + dy <= inner)


def _sample_brain_pixel(u: float, v: float, *, maskable: bool) -> tuple[int, int, int, int]:
    """Sample one normalized icon coordinate ``(u, v)`` in ``[0, 64]``."""
    if maskable:
        # Full-bleed background with 20% safe-zone inset (scale 0.6 centered at 32,32).
        su = (u - 32.0) / 0.6 + 32.0
        sv = (v - 32.0) / 0.6 + 32.0
        if not (0.0 <= su <= 64.0 and 0.0 <= sv <= 64.0):
            return _BG
        u, v = su, sv
    else:
        if not _in_round_rect(u, v, 1.0, 1.0, 63.0, 63.0, 14.0):
            return _TRANSPARENT
        if not _in_round_rect(u, v, 4.0, 4.0, 60.0, 60.0, 11.5):
            return _BORDER

    # Outer chat bubble border + inner raised surface.
    in_bubble_outer = _in_round_rect(u, v, 10.0, 12.0, 54.0, 44.0, 9.0)
    in_bubble_inner = _in_round_rect(u, v, 12.8, 14.8, 51.2, 41.2, 6.8)
    # Chat tail triangle pointing down-left.
    in_tail = (43.0 <= v <= 53.0) and (u >= 18.0 + (53.0 - v) * 0.25) and (u <= 30.0 - (v - 43.0) * 1.1)

    if _in_spark(u, v, 32.0, 28.0, 10.8, 4.2):
        return _ACCENT
    if _in_circle(u, v, 19.0, 21.0, 2.3):
        return _TEXT
    if _in_circle(u, v, 45.0, 21.0, 2.3):
        return _INFO
    if _in_circle(u, v, 45.0, 35.0, 2.1):
        return _TEXT
    if in_bubble_inner:
        return _SURFACE
    if in_bubble_outer or in_tail:
        return _ACCENT
    return _BG


@functools.lru_cache(maxsize=8)
def build_brain_png_icon(size: int, *, maskable: bool = False) -> bytes:
    """Render a deterministic RGBA PNG icon of exact dimensions ``(size, size)``.

    Uses a crisp base grid with integer row/column upscaling so 512x512 icons
    encode in a few milliseconds using pure stdlib ``zlib`` + ``struct``.
    """
    if size <= 0 or size > 2048:
        raise ValueError(f"icon size out of bounds: {size}")
    if size >= 256 and size % 4 == 0:
        scale = 4
    elif size >= 180 and size % 2 == 0:
        scale = 2
    else:
        scale = 1
    base = size // scale

    raw_rows = bytearray()
    for by in range(base):
        v = ((by + 0.5) / base) * 64.0
        row_pixels = bytearray(base * scale * 4)
        offset = 0
        for bx in range(base):
            u = ((bx + 0.5) / base) * 64.0
            r, g, b, a = _sample_brain_pixel(u, v, maskable=maskable)
            chunk = bytes((r, g, b, a)) * scale
            row_pixels[offset : offset + len(chunk)] = chunk
            offset += len(chunk)
        for _ in range(scale):
            raw_rows.append(0)  # PNG filter type 0 (None)
            raw_rows.extend(row_pixels)

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw_rows), level=6)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", idat)
        + _png_chunk(b"IEND", b"")
    )
