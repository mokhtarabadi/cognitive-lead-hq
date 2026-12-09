#!/usr/bin/env python3
# Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
"""Standalone Gemini CLI OAuth login that survives a headless SSH session.

The Gemini CLI (0.73.x) performs its OAuth login inside the TUI. That path
has three properties which make it unusable from a remote terminal:

1. The manual-code prompt aborts after five minutes (`readline` timer) and
   prints a *fresh* URL with a *fresh* PKCE challenge.
2. A failed exchange is retried once, again with a new challenge, so a code
   copied from an earlier screen can never be exchanged.
3. The error text is rendered into the alternate screen and disappears when
   the terminal closes, so the real Google error is never visible.

This helper does one thing: a single PKCE authorization, no timer, no
retry, and the exact Google error body printed as JSON. On success it
writes the same file the CLI itself writes and the CLI then starts
already authenticated.

Usage (on the machine that runs the CLI, over SSH is fine):

    python3 scripts/gemini_oauth_login.py

Open the printed URL in a browser, approve, copy the code Google shows,
and paste it at the prompt. The code is exchanged immediately by the same
process that generated the challenge, so the verifier can never drift.

Options:
    --dry-run       Print the authorization URL and stop. Nothing is
                    exchanged and nothing is written; use it to confirm the
                    client registration still accepts the redirect URI.
    --state PATH    Two-step mode. The first run prints the URL and saves the
                    PKCE verifier to PATH (mode 0600); a later run with
                    --exchange exchanges the code. Use this when the code is
                    supplied by someone else, or when the URL and the code are
                    answered in different processes.
    --exchange CODE Exchange CODE using the verifier saved by --state.
    --verbose       Print each step (client discovery, challenge, exchange).

Exit codes:
    0  credentials written to ~/.gemini/oauth_creds.json
    1  exchange failed (Google error printed verbatim, nothing written)
    2  usage error or the installed CLI bundle could not be read
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import secrets
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

# The CLI hard-codes this redirect in `authWithUserCode`; Google registers it
# as an installed-app (out-of-band) destination for this client.
REDIRECT_URI = "https://codeassist.google.com/authcode"
SCOPES = (
    "https://www.googleapis.com/auth/cloud-platform",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/userinfo.profile",
)
TOKEN_URL = "https://oauth2.googleapis.com/token"
CREDS_PATH = Path.home() / ".gemini" / "oauth_creds.json"


def log(verbose: bool, message: str) -> None:
    """Print a progress line only when --verbose is active."""
    if verbose:
        print(f"[gemini-login] {message}", file=sys.stderr, flush=True)


def find_bundle_dir() -> Path:
    """Locate the installed @google/gemini-cli bundle directory.

    The OAuth client id and secret are read from the installed bundle rather
    than copied into this script, so a future upstream rotation is picked up
    instead of silently producing `invalid_client`.

    Returns:
        Absolute path to the bundle directory.

    Raises:
        RuntimeError: When the global npm root or the bundle is missing.
    """
    try:
        npm_root = subprocess.run(
            ["npm", "root", "-g"],
            capture_output=True,
            text=True,
            timeout=30,
            check=True,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError) as exc:
        raise RuntimeError(f"cannot run `npm root -g`: {exc}") from exc
    bundle = Path(npm_root) / "@google" / "gemini-cli" / "bundle"
    if not bundle.is_dir():
        raise RuntimeError(f"Gemini CLI bundle not found at {bundle}")
    return bundle


def extract_oauth_client(bundle: Path) -> tuple[str, str]:
    """Read the OAuth client id and secret out of the bundled JavaScript.

    Args:
        bundle: Directory holding the CLI's compiled chunks.

    Returns:
        A `(client_id, client_secret)` tuple.

    Raises:
        RuntimeError: When either constant is not found.
    """
    client_id = client_secret = None
    for path in sorted(bundle.glob("*.js")):
        text = path.read_text(errors="ignore")
        if client_id is None:
            marker = 'OAUTH_CLIENT_ID = "'
            at = text.find(marker)
            if at != -1:
                start = at + len(marker)
                client_id = text[start : text.index('"', start)]
        if client_secret is None:
            marker = 'OAUTH_CLIENT_SECRET = "'
            at = text.find(marker)
            if at != -1:
                start = at + len(marker)
                client_secret = text[start : text.index('"', start)]
        if client_id and client_secret:
            break
    if not client_id or not client_secret:
        raise RuntimeError("OAuth client id/secret not found in the CLI bundle")
    return client_id, client_secret


def pkce_pair() -> tuple[str, str]:
    """Build an RFC 7636 S256 verifier/challenge pair.

    Returns:
        `(code_verifier, code_challenge)` as unpadded base64url strings.
    """
    verifier = base64.urlsafe_b64encode(secrets.token_bytes(48)).decode().rstrip("=")
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    challenge = base64.urlsafe_b64encode(digest).decode().rstrip("=")
    return verifier, challenge


def build_auth_url(client_id: str, challenge: str, state: str) -> str:
    """Assemble the consent URL for the installed-app redirect.

    `prompt=consent` is included so Google always returns a refresh token;
    without it a repeat consent can yield an access token only, which dies
    after an hour and silently breaks the CLI later.

    Args:
        client_id: OAuth client identifier from the CLI bundle.
        challenge: PKCE S256 code challenge.
        state: Opaque anti-CSRF value echoed back by Google.

    Returns:
        A fully qualified accounts.google.com authorization URL.
    """
    params = {
        "client_id": client_id,
        "redirect_uri": REDIRECT_URI,
        "response_type": "code",
        "scope": " ".join(SCOPES),
        "access_type": "offline",
        "prompt": "consent",
        "code_challenge_method": "S256",
        "code_challenge": challenge,
        "state": state,
    }
    return "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode(
        params
    )


def normalize_code(raw: str) -> str:
    """Clean a pasted authorization code.

    Users paste one of three things: the bare code, the bare code with
    surrounding whitespace from a terminal selection, or the whole redirect
    URL. All three are reduced to the bare code so the exchange is not
    rejected for a cosmetic reason.

    Args:
        raw: Whatever was typed or pasted at the prompt.

    Returns:
        The trimmed authorization code, possibly the empty string.
    """
    value = raw.strip().strip("'\"")
    if "code=" in value:
        query = urllib.parse.urlparse(value).query or value.split("?", 1)[-1]
        value = urllib.parse.parse_qs(query).get("code", [value])[0]
    return value.strip()


def exchange_code(client_id: str, client_secret: str, code: str, verifier: str) -> dict:
    """Trade an authorization code for tokens at Google's token endpoint.

    Args:
        client_id: OAuth client identifier.
        client_secret: OAuth client secret (required by this client type).
        code: Authorization code from the consent screen.
        verifier: The PKCE verifier that produced the challenge in the URL.

    Returns:
        The decoded token response.

    Raises:
        RuntimeError: Carrying Google's exact `error`/`error_description`
            plus the HTTP status, so the caller never guesses a cause.
    """
    body = urllib.parse.urlencode(
        {
            "grant_type": "authorization_code",
            "code": code,
            "code_verifier": verifier,
            "client_id": client_id,
            "client_secret": client_secret,
            "redirect_uri": REDIRECT_URI,
        }
    ).encode()
    request = urllib.request.Request(
        TOKEN_URL,
        data=body,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(errors="replace")
        raise RuntimeError(f"HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(
            f"network failure reaching {TOKEN_URL}: {exc.reason}"
        ) from exc


def credentials_from_tokens(tokens: dict) -> dict:
    """Convert a token response into the CLI's credentials file shape.

    The CLI writes `client.credentials` from google-auth-library, which uses
    `expiry_date` in milliseconds since the epoch. A wrong shape here means
    the CLI re-runs its own login on the next start.

    Args:
        tokens: Decoded token endpoint response.

    Returns:
        Credentials dict ready to serialize.
    """
    expires_in = int(tokens.get("expires_in") or 3599)
    creds = {
        "access_token": tokens["access_token"],
        "scope": tokens.get("scope", " ".join(SCOPES)),
        "token_type": tokens.get("token_type", "Bearer"),
        "expiry_date": int((time.time() + expires_in) * 1000),
    }
    if tokens.get("refresh_token"):
        creds["refresh_token"] = tokens["refresh_token"]
    if tokens.get("id_token"):
        creds["id_token"] = tokens["id_token"]
    return creds


def write_credentials(creds: dict) -> Path:
    """Write the credentials file with owner-only permissions.

    Args:
        creds: Credentials dict to persist.

    Returns:
        The path written.
    """
    CREDS_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(creds, indent=2)
    temp = CREDS_PATH.with_suffix(".tmp")
    temp.write_text(payload)
    os.chmod(temp, 0o600)
    temp.replace(CREDS_PATH)
    os.chmod(CREDS_PATH, 0o600)
    return CREDS_PATH


def write_state(path: Path, state: dict) -> None:
    """Persist the PKCE verifier between two processes.

    The verifier is as sensitive as the code it will validate, so the file is
    created owner-only and deleted by the exchange step.

    Args:
        path: Where to write the state file.
        state: Dict holding client id, client secret and verifier.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state))
    os.chmod(path, 0o600)


def read_state(path: Path) -> dict:
    """Load a state file written by `write_state`.

    Args:
        path: State file location.

    Returns:
        The decoded state dict.

    Raises:
        RuntimeError: When the file is missing or not valid JSON.
    """
    try:
        return json.loads(path.read_text())
    except FileNotFoundError as exc:
        raise RuntimeError(
            f"no state file at {path}; run without --exchange first"
        ) from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"state file at {path} is not valid JSON: {exc}") from exc


def main() -> int:
    """Run the single-shot login flow.

    Returns:
        Process exit code: 0 success, 1 exchange failure, 2 setup failure.
    """
    parser = argparse.ArgumentParser(
        description="Single-shot Gemini CLI OAuth login for headless machines."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="print the authorization URL and stop without exchanging",
    )
    parser.add_argument(
        "--state",
        metavar="PATH",
        help="save/load the PKCE verifier so the exchange can run separately",
    )
    parser.add_argument(
        "--exchange",
        metavar="CODE",
        help="exchange CODE using the verifier saved by --state",
    )
    parser.add_argument(
        "--verbose", action="store_true", help="print progress lines to stderr"
    )
    args = parser.parse_args()

    if args.exchange and not args.state:
        print("error: --exchange requires --state", file=sys.stderr)
        return 2

    # --- Step 2 of two-step mode: exchange a code supplied elsewhere. ---
    if args.exchange:
        state_path = Path(args.state)
        try:
            state = read_state(state_path)
            tokens = exchange_code(
                state["client_id"],
                state["client_secret"],
                normalize_code(args.exchange),
                state["verifier"],
            )
        except RuntimeError as exc:
            print("\nExchange failed. Google's exact response:\n", file=sys.stderr)
            print(f"  {exc}", file=sys.stderr)
            print(
                "\nNothing was written. Re-run without --exchange to get a "
                "fresh URL; never reuse a code from a previous run.",
                file=sys.stderr,
            )
            return 1
        path = write_credentials(credentials_from_tokens(tokens))
        state_path.unlink(missing_ok=True)
        print(f"Credentials written to {path}")
        print("Verify with:")
        print(
            "  GEMINI_FORCE_FILE_STORAGE=true gemini -p "
            '"Reply with exactly: GEMINI_LIVE_OK"'
        )
        return 0

    try:
        bundle = find_bundle_dir()
        log(args.verbose, f"bundle: {bundle}")
        client_id, client_secret = extract_oauth_client(bundle)
    except RuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    verifier, challenge = pkce_pair()
    url = build_auth_url(client_id, challenge, secrets.token_hex(32))

    print("\nOpen this URL in a browser on any machine, sign in, approve:\n")
    print(url)
    print()

    if args.state:
        write_state(
            Path(args.state),
            {
                "client_id": client_id,
                "client_secret": client_secret,
                "verifier": verifier,
            },
        )
        log(args.verbose, f"verifier saved to {args.state}")
        print(f"Verifier saved to {args.state}.")
        print(f"Next: --state {args.state} --exchange <code>")
        return 0

    if args.dry_run:
        print("--dry-run: nothing exchanged, nothing written.")
        return 0

    print("Google then shows a code. Paste it here and press Enter.")
    print("Press Ctrl-C to abort; nothing is written unless the exchange succeeds.\n")
    try:
        raw = input("code: ")
    except (EOFError, KeyboardInterrupt):
        print("\naborted", file=sys.stderr)
        return 1

    code = normalize_code(raw)
    if not code:
        print("error: no code entered", file=sys.stderr)
        return 1

    log(args.verbose, f"exchanging code of length {len(code)}")
    try:
        tokens = exchange_code(client_id, client_secret, code, verifier)
    except RuntimeError as exc:
        print("\nExchange failed. Google's exact response:\n", file=sys.stderr)
        print(f"  {exc}", file=sys.stderr)
        print(
            "\nNothing was written. Re-run this script to get a fresh URL; "
            "never reuse a code from a previous run.",
            file=sys.stderr,
        )
        return 1

    path = write_credentials(credentials_from_tokens(tokens))
    print(f"\nCredentials written to {path}")
    print("Verify with:")
    print(
        '  GEMINI_FORCE_FILE_STORAGE=true gemini -p "Reply with exactly: GEMINI_LIVE_OK"'
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
