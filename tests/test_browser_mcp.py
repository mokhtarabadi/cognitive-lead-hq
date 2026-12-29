"""TDD tests for Task 494: headless browser MCP wrapper, service unit, docs, skill, and 8-harness wiring.

Covers 4 categories (Happy, Boundary, Negative, Live Handshake & Tool Parity):
- Launcher CLI validation (--dry-run, loopback host, port bounds, origin/viewport injection rejection, DSP hygiene)
- Systemd user service hardening (MemoryMax, TasksMax, Restart, TZ=UTC, zero secrets)
- Cross-harness wiring across root opencode.json and all 8 harnesses (preserving Brain zero-MCP & ZAC denies)
- Living docs + browser-qa SKILL.md grounded strictly in real @playwright/mcp@0.0.88 tools/list output
- Live ephemeral loopback Streamable HTTP handshake (initialize -> notifications/initialized -> tools/list)
"""

from __future__ import annotations

import json
import os
import re
import socket
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
SERVER_DIR = REPO / "mcp-browser-server"
LAUNCHER = SERVER_DIR / "run-browser-mcp.sh"
SERVICE_UNIT = REPO / "services" / "mcp-browser.service"
SKILL_FILE = REPO / "skill-templates" / "browser-qa" / "SKILL.md"
README_FILE = SERVER_DIR / "README.md"
DECISIONS_FILE = SERVER_DIR / "DECISIONS.md"


def _sanitized_env(**overrides: str) -> dict[str, str]:
    """Return a clean copy of os.environ without MCP_BROWSER_* overrides."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("MCP_BROWSER_")}
    env.update(overrides)
    return env


def _free_loopback_port() -> int:
    """Allocate an unused ephemeral TCP port on 127.0.0.1."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _parse_mcp_body(body: str) -> dict:
    """Parse either JSON or SSE data: line payloads from Streamable HTTP MCP."""
    text = body.strip()
    if text.startswith("{"):
        return json.loads(text)
    for line in text.splitlines():
        if line.startswith("data:"):
            return json.loads(line[5:].strip())
    raise AssertionError(f"Unparseable MCP response body: {text[:240]}")


def test_run_browser_mcp_dry_run_default_argv():
    """Default --dry-run emits verified playwright-mcp binary with safe loopback flags."""
    res = subprocess.run(
        ["bash", str(LAUNCHER), "--dry-run"],
        capture_output=True,
        text=True,
        env=_sanitized_env(),
        check=False,
    )
    assert res.returncode == 0, res.stderr
    lines = res.stdout.strip().splitlines()
    assert lines[0].endswith("node_modules/.bin/playwright-mcp"), lines
    assert "--host" in lines and lines[lines.index("--host") + 1] == "127.0.0.1"
    assert "--port" in lines and lines[lines.index("--port") + 1] == "8109"
    assert "--headless" in lines
    assert "--isolated" in lines
    assert (
        "--allowed-hosts" not in lines
    )  # built-in default safely allows localhost + loopback IPs with ports


@pytest.mark.parametrize(
    "bad_host",
    ["0.0.0.0", "::", "192.168.1.10", "example.com", "127.0.0.2", "127.0.0.1 --bad"],
)
def test_run_browser_mcp_rejects_non_loopback_host(bad_host: str):
    """Non-loopback or injected host values must fail closed with exit 2."""
    res = subprocess.run(
        ["bash", str(LAUNCHER), "--dry-run"],
        capture_output=True,
        text=True,
        env=_sanitized_env(MCP_BROWSER_HOST=bad_host),
        check=False,
    )
    assert res.returncode == 2
    assert res.stderr.strip() != ""


@pytest.mark.parametrize(
    "bad_port",
    ["0", "80", "1023", "65536", "abc", "8109;id", "08109"],
)
def test_run_browser_mcp_rejects_invalid_port(bad_port: str):
    """Out-of-range, leading-zero, or injected port values must fail closed with exit 2."""
    res = subprocess.run(
        ["bash", str(LAUNCHER), "--dry-run"],
        capture_output=True,
        text=True,
        env=_sanitized_env(MCP_BROWSER_PORT=bad_port),
        check=False,
    )
    assert res.returncode == 2
    assert res.stderr.strip() != ""


def test_run_browser_mcp_accepts_ipv6_loopback_and_valid_custom_port():
    """IPv6 loopback ::1 and valid high port 18109 pass strict validation."""
    res = subprocess.run(
        ["bash", str(LAUNCHER), "--dry-run"],
        capture_output=True,
        text=True,
        env=_sanitized_env(MCP_BROWSER_HOST="::1", MCP_BROWSER_PORT="18109"),
        check=False,
    )
    assert res.returncode == 0, res.stderr
    lines = res.stdout.strip().splitlines()
    assert lines[lines.index("--host") + 1] == "::1"
    assert lines[lines.index("--port") + 1] == "18109"


def test_run_browser_mcp_origin_host_viewport_overrides_and_injection_rejection():
    """Valid overrides pass through; wildcard '*', leading '-', file://, empty items, and bad viewports exit 2."""
    ok = subprocess.run(
        ["bash", str(LAUNCHER), "--dry-run"],
        capture_output=True,
        text=True,
        env=_sanitized_env(
            MCP_BROWSER_ALLOWED_ORIGINS="https://[::1]:8443;http://127.0.0.1:8110",
            MCP_BROWSER_ALLOWED_HOSTS="[::1]:8109,localhost:8109",
            MCP_BROWSER_VIEWPORT="1280x800",
        ),
        check=False,
    )
    assert ok.returncode == 0, ok.stderr
    lines = ok.stdout.strip().splitlines()
    assert (
        lines[lines.index("--allowed-origins") + 1]
        == "https://[::1]:8443;http://127.0.0.1:8110"
    )
    assert lines[lines.index("--allowed-hosts") + 1] == "[::1]:8109,localhost:8109"
    assert lines[lines.index("--viewport-size") + 1] == "1280x800"

    for env_key, bad_val in [
        ("MCP_BROWSER_ALLOWED_HOSTS", "*"),
        ("MCP_BROWSER_ALLOWED_HOSTS", "--no-sandbox"),
        ("MCP_BROWSER_ALLOWED_HOSTS", "-h"),
        ("MCP_BROWSER_ALLOWED_HOSTS", "127.0.0.1,,localhost"),
        ("MCP_BROWSER_ALLOWED_HOSTS", "localhost;id"),
        ("MCP_BROWSER_ALLOWED_ORIGINS", "--browser=chrome"),
        ("MCP_BROWSER_ALLOWED_ORIGINS", "file:///etc/passwd"),
        ("MCP_BROWSER_ALLOWED_ORIGINS", "http://127.0.0.1:8110;;"),
        ("MCP_BROWSER_ALLOWED_ORIGINS", "http://127.0.0.1:8110\nhttp://evil.com"),
        ("MCP_BROWSER_ALLOWED_ORIGINS", "http://127.0.0.1:8110 $(id)"),
        ("MCP_BROWSER_VIEWPORT", "1280x800;id"),
        ("MCP_BROWSER_VIEWPORT", "80x80"),
    ]:
        bad = subprocess.run(
            ["bash", str(LAUNCHER), "--dry-run"],
            capture_output=True,
            text=True,
            env=_sanitized_env(**{env_key: bad_val}),
            check=False,
        )
        assert bad.returncode == 2, f"{env_key}={bad_val!r} should exit 2"


def test_run_browser_mcp_rejects_unsupported_cli_flag():
    """Unsupported CLI flags must fail closed with exit 2 and stderr diagnostic."""
    res = subprocess.run(
        ["bash", str(LAUNCHER), "--unknown"],
        capture_output=True,
        text=True,
        env=_sanitized_env(),
        check=False,
    )
    assert res.returncode == 2
    assert res.stderr.strip() != ""


def test_run_browser_mcp_missing_binary_exits_1():
    """Missing executable without --dry-run must exit 1 with stderr diagnostic."""
    res = subprocess.run(
        ["bash", str(LAUNCHER)],
        capture_output=True,
        text=True,
        env=_sanitized_env(MCP_BROWSER_BIN="/nonexistent/playwright-mcp"),
        check=False,
    )
    assert res.returncode == 1
    assert res.stderr.strip() != ""


def test_package_json_pins_version_and_node_20_engine():
    """package.json must pin @playwright/mcp@0.0.88 and match upstream engines.node >=20."""
    pkg = json.loads((SERVER_DIR / "package.json").read_text(encoding="utf-8"))
    assert pkg["dependencies"]["@playwright/mcp"] == "0.0.88"
    assert pkg["engines"]["node"] == ">=20"


def test_run_browser_mcp_defensive_shell_protocol():
    """Launcher obeys DSP: strict mode, no 2>/dev/null, executable bit, sibling docs pointer."""
    text = LAUNCHER.read_text(encoding="utf-8")
    assert "set -euo pipefail" in text
    assert "2>/dev/null" not in text
    assert os.access(LAUNCHER, os.X_OK)
    assert (
        "# Sibling Docs: mcp-browser-server/README.md | Decisions: mcp-browser-server/DECISIONS.md"
        in text
    )


def test_mcp_browser_service_unit_hardening():
    """systemd unit enforces MemoryMax=1536M, TasksMax=256, Restart=always, TZ=UTC, zero secrets."""
    text = SERVICE_UNIT.read_text(encoding="utf-8")
    assert "MemoryMax=1536M" in text
    assert "TasksMax=256" in text
    assert "Restart=always" in text
    assert "Environment=TZ=UTC" in text
    assert "run-browser-mcp.sh" in text
    assert "127.0.0.1" in text
    for secret_tok in ("PASSWORD=", "TOKEN=", "API_KEY=", "SECRET="):
        assert secret_tok not in text


def test_all_eight_harnesses_and_root_wire_browser_mcp():
    """Root opencode.json and all 8 harnesses register browser at http://127.0.0.1:8109/mcp."""
    root_oc = json.loads((REPO / "opencode.json").read_text(encoding="utf-8"))
    # Preserve V2 Repo-to-Global Split: repo opencode.json carries permissions only, no mcp block.
    assert "mcp" not in root_oc
    assert root_oc["permission"]["browser_*"] == "allow"
    assert root_oc["permission"]["browser_run_code_unsafe"] == "deny"
    assert root_oc["permission"]["browser_browser_run_code_unsafe"] == "deny"
    assert root_oc["permission"]["shell"]["git commit"] == "deny"

    oc_tpl = json.loads(
        (REPO / "harnesses/cognitive-lead-opencode/opencode.json.template").read_text(
            encoding="utf-8"
        )
    )
    assert oc_tpl["mcp"]["servers"]["browser"]["url"] == "http://127.0.0.1:8109/mcp"
    assert oc_tpl["permission"]["browser_*"] == "allow"
    assert oc_tpl["permission"]["browser_run_code_unsafe"] == "deny"
    assert oc_tpl["permission"]["browser_browser_run_code_unsafe"] == "deny"

    agy_mcp = json.loads(
        (REPO / "harnesses/cognitive-lead-agy/mcp_config.json").read_text(
            encoding="utf-8"
        )
    )
    assert agy_mcp["mcpServers"]["browser"]["serverUrl"] == "http://127.0.0.1:8109/mcp"
    agy_set = json.loads(
        (REPO / "harnesses/cognitive-lead-agy/settings.json.template").read_text(
            encoding="utf-8"
        )
    )
    assert "mcp(cognitive-lead_browser/*)" in agy_set["permissions"]["allow"]
    assert (
        "mcp(cognitive-lead_browser/browser_run_code_unsafe)"
        in agy_set["permissions"]["deny"]
    )

    cur_mcp = json.loads(
        (REPO / "harnesses/cognitive-lead-cursor/mcp.json").read_text(encoding="utf-8")
    )
    assert cur_mcp["mcpServers"]["browser"]["url"] == "http://127.0.0.1:8109/mcp"
    cur_perm = json.loads(
        (
            REPO / "harnesses/cognitive-lead-cursor/cli-config.permissions.json"
        ).read_text(encoding="utf-8")
    )
    assert "Mcp(browser:*)" in cur_perm["permissions"]["allow"]
    assert "Mcp(browser:browser_run_code_unsafe)" in cur_perm["permissions"]["deny"]

    grok_toml = (REPO / "harnesses/cognitive-lead-grok/config.toml.template").read_text(
        encoding="utf-8"
    )
    assert "[mcp_servers.browser]" in grok_toml
    assert 'url = "http://127.0.0.1:8109/mcp"' in grok_toml

    gem_ext = json.loads(
        (REPO / "harnesses/cognitive-lead-gemini/gemini-extension.json").read_text(
            encoding="utf-8"
        )
    )
    assert gem_ext["mcpServers"]["browser"]["httpUrl"] == "http://127.0.0.1:8109/mcp"
    assert "8 MCP servers" in gem_ext["description"]
    assert "27+1 skills" in gem_ext["description"]
    assert "mcp_browser_browser_run_code_unsafe" in gem_ext["excludeTools"]
    gem_zac = (REPO / "harnesses/cognitive-lead-gemini/policies/zac.toml").read_text(
        encoding="utf-8"
    )
    assert 'toolName = "mcp_browser_browser_run_code_unsafe"' in gem_zac

    claude_mcp = json.loads(
        (REPO / "harnesses/cognitive-lead-claude/.mcp.json").read_text(encoding="utf-8")
    )
    assert claude_mcp["mcpServers"]["browser"]["url"] == "http://127.0.0.1:8109/mcp"

    codex_toml = (
        REPO / "harnesses/cognitive-lead-codex/config.toml.template"
    ).read_text(encoding="utf-8")
    assert "[mcp_servers.browser]" in codex_toml
    assert 'url = "http://127.0.0.1:8109/mcp"' in codex_toml

    muse_mcp = json.loads(
        (REPO / "harnesses/cognitive-lead-muse/mcp.json").read_text(encoding="utf-8")
    )
    assert muse_mcp["mcpServers"]["browser"]["url"] == "http://127.0.0.1:8109/mcp"

    # Zero openchamber leaks across any modified config
    for path in (
        REPO / "opencode.json",
        REPO / "harnesses/cognitive-lead-opencode/opencode.json.template",
        REPO / "harnesses/cognitive-lead-agy/mcp_config.json",
        REPO / "harnesses/cognitive-lead-cursor/mcp.json",
        REPO / "harnesses/cognitive-lead-grok/config.toml.template",
        REPO / "harnesses/cognitive-lead-gemini/gemini-extension.json",
    ):
        assert "openchamber" not in path.read_text(encoding="utf-8").lower(), path

    # Brain profiles stay zero-MCP
    agy_brain = (
        REPO / "harnesses/cognitive-lead-agy/agents/cognitive-brain.md"
    ).read_text(encoding="utf-8")
    assert "inheritMcp: false" in agy_brain
    gem_brain = json.loads(
        (REPO / "harnesses/cognitive-lead-gemini/settings.brain.json").read_text(
            encoding="utf-8"
        )
    )
    assert "mcp" not in gem_brain["tools"]
    assert gem_brain["mcp"]["allowed"] == []


def test_browser_qa_skill_and_docs_grounded_in_real_tools():
    """Skill and living docs stay under 23 KB, separate :8109 from :8107, and avoid openchamber_*."""
    readme = README_FILE.read_text(encoding="utf-8")
    decisions = DECISIONS_FILE.read_text(encoding="utf-8")
    skill = SKILL_FILE.read_text(encoding="utf-8")

    assert len(skill.encode("utf-8")) < 23000
    assert "ADR-001" in decisions
    for text in (readme, skill):
        assert "8109" in text
        assert "8107" in text
        assert "blowsh" in text
        assert "browser_snapshot" in text
        assert "browser_close" in text
        assert "openchamber_" not in text


def test_live_loopback_mcp_handshake_and_skill_tool_parity():
    """Live ephemeral Streamable HTTP handshake confirms exact 1:1 browser_* tool parity."""
    if not (SERVER_DIR / "node_modules" / ".bin" / "playwright-mcp").is_file():
        pytest.skip("mcp-browser-server/node_modules not installed")
    port = _free_loopback_port()
    proc = subprocess.Popen(
        ["bash", str(LAUNCHER)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=_sanitized_env(MCP_BROWSER_HOST="127.0.0.1", MCP_BROWSER_PORT=str(port)),
    )
    try:
        url = f"http://127.0.0.1:{port}/mcp"
        base_headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        }

        def post(payload: dict, sid: str | None = None) -> tuple[int, str | None, str]:
            hdrs = dict(base_headers)
            if sid:
                hdrs["Mcp-Session-Id"] = sid
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers=hdrs,
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                return (
                    resp.status,
                    resp.headers.get("Mcp-Session-Id")
                    or resp.headers.get("mcp-session-id"),
                    resp.read().decode("utf-8"),
                )

        sid = None
        last_err: Exception | None = None
        for _ in range(40):
            if proc.poll() is not None:
                raise AssertionError(
                    f"playwright-mcp exited early ({proc.returncode}): {proc.stderr.read()}"
                )
            try:
                status, sid, _body = post(
                    {
                        "jsonrpc": "2.0",
                        "id": 1,
                        "method": "initialize",
                        "params": {
                            "protocolVersion": "2025-03-26",
                            "capabilities": {},
                            "clientInfo": {"name": "hq-pytest-probe", "version": "1.0"},
                        },
                    }
                )
                assert status == 200
                break
            except Exception as exc:
                last_err = exc
                time.sleep(0.2)
        else:
            raise AssertionError(f"Server did not become ready on :{port}: {last_err}")

        try:
            post({"jsonrpc": "2.0", "method": "notifications/initialized"}, sid=sid)
        except urllib.error.HTTPError:
            pass

        status, _, body = post(
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
            sid=sid,
        )
        assert status == 200
        tools_payload = _parse_mcp_body(body)
        real_tools = {t["name"] for t in tools_payload["result"]["tools"]}
        assert "browser_snapshot" in real_tools
        assert "browser_navigate" in real_tools

        # Verify exact 1:1 parity: zero unknown tools AND zero omitted real tools.
        for doc_path in (SKILL_FILE, README_FILE):
            cited = set(
                re.findall(
                    r"`(browser_[a-z0-9_]+)`", doc_path.read_text(encoding="utf-8")
                )
            )
            assert cited == real_tools, (
                f"{doc_path.name} tool mismatch: unknown={sorted(cited - real_tools)}, "
                f"omitted={sorted(real_tools - cited)}"
            )
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


def test_llm_txt_provisions_browser_server_before_starting_service_and_cursor_doc_lists_8():
    """LLM.txt must copy/install mcp-browser-server before enabling mcp-browser.service, and docs/cursor.md must list 8 daemons."""
    llm = (REPO / "LLM.txt").read_text(encoding="utf-8")
    copy_idx = llm.find("mcp-browser-server")
    npm_idx = llm.find("npm install --no-package-lock")
    enable_idx = llm.find(
        "for s in lint context memory brain telegram planner browser; do"
    )
    assert copy_idx != -1, "LLM.txt missing mcp-browser-server copy step"
    assert npm_idx != -1, "LLM.txt missing npm install --no-package-lock step"
    assert enable_idx != -1, "LLM.txt missing browser in systemd enable loop"
    assert copy_idx < enable_idx, (
        "LLM.txt must copy mcp-browser-server before enabling mcp-browser.service"
    )
    assert npm_idx < enable_idx, (
        "LLM.txt must run npm install before enabling mcp-browser.service"
    )

    cursor_doc = (REPO / "docs/cursor.md").read_text(encoding="utf-8")
    assert "all 8 daemons" in cursor_doc
    assert "all 7 daemons" not in cursor_doc


def _make_argv_stub(tmp_path: Path) -> tuple[Path, Path]:
    """Create an executable playwright-mcp stub that records argv and PATH to JSON."""
    argv_out = tmp_path / "captured.json"
    stub = tmp_path / "playwright-mcp-stub"
    stub.write_text(
        f"""#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
Path({str(argv_out)!r}).write_text(
    json.dumps({{"argv": sys.argv[1:], "path": os.environ.get("PATH", "")}}),
    encoding="utf-8",
)
""",
        encoding="utf-8",
    )
    stub.chmod(0o755)
    return stub, argv_out


def test_launcher_accepts_executable_path_and_no_sandbox_flags(tmp_path: Path):
    """MCP_BROWSER_EXECUTABLE_PATH and MCP_BROWSER_NO_SANDBOX=1 pass through to playwright-mcp argv."""
    stub, argv_out = _make_argv_stub(tmp_path)
    stub_chrome = tmp_path / "chrome-headless-shell"
    stub_chrome.write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
    stub_chrome.chmod(0o755)

    res = subprocess.run(
        ["bash", str(LAUNCHER)],
        capture_output=True,
        text=True,
        env=_sanitized_env(
            MCP_BROWSER_BIN=str(stub),
            MCP_BROWSER_EXECUTABLE_PATH=str(stub_chrome),
            MCP_BROWSER_NO_SANDBOX="1",
        ),
        check=False,
    )
    assert res.returncode == 0, res.stderr
    captured = json.loads(argv_out.read_text(encoding="utf-8"))
    argv = captured["argv"]
    assert "--no-sandbox" in argv
    assert "--executable-path" in argv
    assert argv[argv.index("--executable-path") + 1] == str(stub_chrome)


@pytest.mark.parametrize("no_sandbox", [None, "0"])
def test_launcher_defaults_omit_no_sandbox_and_executable_path(
    tmp_path: Path, no_sandbox: str | None
):
    """Default launcher argv omits --no-sandbox and --executable-path."""
    stub, argv_out = _make_argv_stub(tmp_path)
    overrides: dict[str, str] = {"MCP_BROWSER_BIN": str(stub)}
    if no_sandbox is not None:
        overrides["MCP_BROWSER_NO_SANDBOX"] = no_sandbox

    res = subprocess.run(
        ["bash", str(LAUNCHER)],
        capture_output=True,
        text=True,
        env=_sanitized_env(**overrides),
        check=False,
    )
    assert res.returncode == 0, res.stderr
    argv = json.loads(argv_out.read_text(encoding="utf-8"))["argv"]
    assert "--no-sandbox" not in argv
    assert "--executable-path" not in argv


@pytest.mark.parametrize(
    ("env_key", "bad_val"),
    [
        ("MCP_BROWSER_NO_SANDBOX", "2"),
        ("MCP_BROWSER_NO_SANDBOX", "true"),
        ("MCP_BROWSER_NO_SANDBOX", "-1"),
        ("MCP_BROWSER_NO_SANDBOX", "yes"),
        ("MCP_BROWSER_EXECUTABLE_PATH", "relative/chrome"),
        ("MCP_BROWSER_EXECUTABLE_PATH", "/tmp/../bin/chrome"),
        ("MCP_BROWSER_EXECUTABLE_PATH", "-/bin/chrome"),
        ("MCP_BROWSER_EXECUTABLE_PATH", "/tmp/bad path/chrome"),
        ("MCP_BROWSER_EXECUTABLE_PATH", "/tmp/a;id"),
        ("MCP_BROWSER_EXECUTABLE_PATH", "/tmp/a:/tmp/chrome"),
        ("MCP_BROWSER_NODE_DIR", "relative/bin"),
        ("MCP_BROWSER_NODE_DIR", "/tmp/../bin"),
        ("MCP_BROWSER_NODE_DIR", "/tmp/bad dir"),
        ("MCP_BROWSER_NODE_DIR", "/tmp/a:/tmp/b"),
    ],
)
def test_launcher_rejects_invalid_portability_env_vars_with_exit_2(
    env_key: str, bad_val: str
):
    """Malformed portability env vars fail closed with exit 2 before exec."""
    res = subprocess.run(
        ["bash", str(LAUNCHER), "--dry-run"],
        capture_output=True,
        text=True,
        env=_sanitized_env(**{env_key: bad_val}),
        check=False,
    )
    assert res.returncode == 2, (
        f"{env_key}={bad_val!r}: rc={res.returncode}, stderr={res.stderr}"
    )
    assert res.stderr.strip() != ""


def test_launcher_rejects_missing_or_non_executable_paths_with_exit_1(tmp_path: Path):
    """Missing, non-executable, or directory portability paths exit 1 before exec."""
    stub, _argv_out = _make_argv_stub(tmp_path)
    non_exec = tmp_path / "chrome-noexec"
    non_exec.write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
    non_exec.chmod(0o644)

    empty_node_dir = tmp_path / "empty-node-bin"
    empty_node_dir.mkdir()

    dir_named_node_bin = tmp_path / "dir-node-bin"
    dir_named_node_sub = dir_named_node_bin / "node"
    dir_named_node_sub.mkdir(parents=True)
    dir_named_node_sub.chmod(0o755)

    for env_key, bad_path in [
        ("MCP_BROWSER_EXECUTABLE_PATH", str(tmp_path / "missing-chrome")),
        ("MCP_BROWSER_EXECUTABLE_PATH", str(non_exec)),
        ("MCP_BROWSER_EXECUTABLE_PATH", str(tmp_path)),
        ("MCP_BROWSER_NODE_DIR", str(empty_node_dir)),
        ("MCP_BROWSER_NODE_DIR", str(dir_named_node_bin)),
    ]:
        res = subprocess.run(
            ["bash", str(LAUNCHER)],
            capture_output=True,
            text=True,
            env=_sanitized_env(MCP_BROWSER_BIN=str(stub), **{env_key: bad_path}),
            check=False,
        )
        assert res.returncode == 1, (
            f"{env_key}={bad_path!r}: rc={res.returncode}, stderr={res.stderr}"
        )
        assert res.stderr.strip() != ""


def test_launcher_resolves_node_via_node_dir_and_nvm_fallback(tmp_path: Path):
    """Explicit MCP_BROWSER_NODE_DIR and automatic nvm fallback prepend node bin to PATH."""
    stub, argv_out = _make_argv_stub(tmp_path)

    # Case 1: Explicit MCP_BROWSER_NODE_DIR prepends to PATH.
    explicit_bin = tmp_path / "custom-node-bin"
    explicit_bin.mkdir()
    explicit_node = explicit_bin / "node"
    explicit_node.write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
    explicit_node.chmod(0o755)

    res1 = subprocess.run(
        ["bash", str(LAUNCHER)],
        capture_output=True,
        text=True,
        env=_sanitized_env(
            MCP_BROWSER_BIN=str(stub), MCP_BROWSER_NODE_DIR=str(explicit_bin)
        ),
        check=False,
    )
    assert res1.returncode == 0, res1.stderr
    path1 = json.loads(argv_out.read_text(encoding="utf-8"))["path"]
    assert path1.split(":")[0] == str(explicit_bin)

    # Case 2: Without node on PATH, automatic nvm fallback uses sort -V and skips directories named node.
    fake_home = tmp_path / "home"
    v20_9_bin = fake_home / ".nvm" / "versions" / "node" / "v20.9.0" / "bin"
    v20_10_bin = fake_home / ".nvm" / "versions" / "node" / "v20.10.0" / "bin"
    v22_dir_node_bin = fake_home / ".nvm" / "versions" / "node" / "v22.0.0" / "bin"
    v20_9_bin.mkdir(parents=True)
    v20_10_bin.mkdir(parents=True)
    v22_dir_node_bin.mkdir(parents=True)
    for bdir in (v20_9_bin, v20_10_bin):
        nbin = bdir / "node"
        nbin.write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
        nbin.chmod(0o755)
    broken_dir_node = v22_dir_node_bin / "node"
    broken_dir_node.mkdir()
    broken_dir_node.chmod(0o755)

    # Minimal PATH without node (keep /bin:/usr/bin only; ensure python3/bash/sort/dirname still resolve).
    node_free_dir = tmp_path / "no-node-path"
    node_free_dir.mkdir()
    for tool in ("bash", "dirname", "cd", "sort", "printf", "python3"):
        found = subprocess.run(
            ["which", tool], capture_output=True, text=True, check=False
        ).stdout.strip()
        if found and Path(found).is_file():
            target = node_free_dir / tool
            if not target.exists():
                target.symlink_to(found)

    env2 = _sanitized_env(
        MCP_BROWSER_BIN=str(stub),
        HOME=str(fake_home),
        PATH=str(node_free_dir),
    )
    res2 = subprocess.run(
        ["bash", str(LAUNCHER)],
        capture_output=True,
        text=True,
        env=env2,
        check=False,
    )
    assert res2.returncode == 0, res2.stderr
    path2 = json.loads(argv_out.read_text(encoding="utf-8"))["path"]
    assert path2.split(":")[0] == str(v20_10_bin)
