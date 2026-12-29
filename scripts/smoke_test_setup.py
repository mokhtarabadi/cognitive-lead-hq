#!/usr/bin/env python3
# Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
"""Unified offline + live setup smoke test suite for Cognitive Lead AI HQ.

Stdlib-only. Uses injectable ``run_cmd``, ``probe_port``, and ``which_fn``
callbacks so every live check (systemd crash-loop detection, TCP ports, CLI
availability, relay token hygiene) is deterministically unit-testable offline.
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
import math
import os
from pathlib import Path
import plistlib
import re
import shutil
import socket
import stat
import subprocess
import sys
import tomllib
from typing import Callable, Optional
import xml.etree.ElementTree as ET

REPO_ROOT = Path(__file__).resolve().parent.parent

ALL_HARNESSES: tuple[str, ...] = (
    "agy",
    "opencode",
    "cursor",
    "grok",
    "gemini",
    "claude",
    "codex",
    "muse",
)
ACTIVE_CLIS: tuple[tuple[str, str], ...] = (
    ("opencode", "opencode"),
    ("agy", "agy"),
    ("cursor", "cursor-agent"),
    ("grok", "grok"),
    ("gemini", "gemini"),
)
SYSTEMD_UNITS: tuple[str, ...] = (
    "brain-viewer",
    "mcp-context",
    "mcp-lint",
    "mcp-memory",
    "mcp-planner",
    "mcp-browser",
    "acp-agy",
    "acp-cursor",
    "acp-gemini",
    "acp-grok",
    "acp-opencode",
    "code-server",
    "web-shell",
    "zen-bridge",
)
LOOPBACK_PORTS: tuple[int, ...] = (8101, 8102, 8103, 8106, 8107, 8108, 8109, 8110)

RunCmdFn = Callable[..., subprocess.CompletedProcess[str]]
ProbePortFn = Callable[[str, int, float], bool]
WhichFn = Callable[[str], Optional[str]]


@dataclass(frozen=True)
class CheckResult:
    """Single smoke-test check outcome."""

    name: str
    ok: bool
    detail: str


def _default_run_cmd(
    argv: list[str],
    *,
    cwd: Optional[Path] = None,
    env: Optional[dict[str, str]] = None,
) -> subprocess.CompletedProcess[str]:
    """Execute a subprocess without shell interpolation."""
    return subprocess.run(
        argv,
        cwd=str(cwd) if cwd else None,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def _default_probe_port(host: str, port: int, timeout: float = 2.0) -> bool:
    """Return True when a loopback TCP port accepts a connection."""
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def _parse_kv(output: str) -> dict[str, str]:
    """Parse ``KEY=VALUE`` lines emitted by ``systemctl --user show``."""
    parsed: dict[str, str] = {}
    for line in output.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            parsed[k.strip()] = v.strip()
    return parsed


def _cursor_agent_path_error(binary_path: str) -> str | None:
    """Return an error string if binary_path resolves to a Grok binary, else None."""
    # Normalize separators and case before checking Grok installation markers.
    real = os.path.realpath(binary_path).replace("\\", "/")
    real_lower = real.lower()
    if "agent-host" in real_lower or "/.grok/" in real_lower:
        return f"Grok-shadowed cursor-agent path: {real}"
    return None


def _cursor_agent_identity(binary_path: str, version_text: str) -> tuple[bool, str]:
    """Return whether a resolved cursor-agent path and --version text are the Cursor CLI."""
    # Fail closed on resolved path before inspecting --version text.
    path_error = _cursor_agent_path_error(binary_path)
    if path_error is not None:
        return False, path_error
    stripped = version_text.strip()
    if not stripped:
        return False, "cursor-agent --version returned empty output"
    lowered = stripped.lower()
    if "grok" in lowered or "[unified]" in lowered:
        return False, f"Grok-shadowed cursor-agent: {stripped}"
    return True, stripped


def check_repo_configs(repo_root: Path = REPO_ROOT) -> list[CheckResult]:
    """Validate retired relay/bridge absence and `scripts/acp-hands.sh` Grok rule."""
    results: list[CheckResult] = []
    results.extend(check_retired_relay_absent(repo_root, include_host=False))

    acp_sh = repo_root / "scripts" / "acp-hands.sh"
    try:
        text = acp_sh.read_text(encoding="utf-8")
        # Extract the grok) case arm so we fail if --agent ever creeps back in.
        m = re.search(r"^\s*grok\)(.*?)^\s*;;", text, flags=re.MULTILINE | re.DOTALL)
        if not m:
            results.append(CheckResult("repo.acp_hands_grok", False, "grok) arm missing"))
        else:
            arm = m.group(1)
            # Ignore comment lines when scanning for the rejected --agent flag.
            code_lines = "\n".join(
                ln for ln in arm.splitlines() if not ln.lstrip().startswith("#")
            )
            ok = "--agent" not in code_lines
            results.append(
                CheckResult(
                    "repo.acp_hands_grok",
                    ok,
                    "no --agent flag" if ok else "grok) arm passes --agent",
                )
            )
    except Exception as exc:
        results.append(CheckResult("repo.acp_hands_grok", False, str(exc)))

    try:
        text = acp_sh.read_text(encoding="utf-8")
        # Require both function definition and an uncommented invocation inside the cursor) case arm.
        has_def = "_cl_require_standalone_cursor_cli()" in text
        cursor_arm = re.search(r"(?ms)^\s*cursor\)\s*(.*?)^\s*;;", text)
        called_in_cursor_arm = bool(
            cursor_arm
            and re.search(r"(?m)^\s*_cl_require_standalone_cursor_cli\b", cursor_arm.group(1))
        )
        ok = has_def and called_in_cursor_arm
        results.append(
            CheckResult(
                "repo.acp_hands_cursor_identity",
                ok,
                "standalone Cursor CLI identity guard active in cursor) arm"
                if ok
                else "cursor identity guard missing or not invoked in cursor) arm",
            )
        )
    except Exception as exc:
        results.append(CheckResult("repo.acp_hands_cursor_identity", False, str(exc)))

    shell_aliases = repo_root / "scripts" / "shell-aliases.sh"
    try:
        alias_text = shell_aliases.read_text(encoding="utf-8")
        # Extract agy() so we fail if unconditional permission bypass returns or auth passthrough drifts.
        agy_match = re.search(r"(?ms)^agy\(\)\s*\{(.*?)^\}", alias_text)
        if not agy_match:
            results.append(
                CheckResult("repo.shell_aliases_agy_zac", False, "agy() function missing")
            )
        else:
            agy_body = agy_match.group(1)
            code_lines = [
                ln.strip()
                for ln in agy_body.splitlines()
                if ln.strip() and not ln.lstrip().startswith("#")
            ]
            # Every non-conditional --dangerously-skip-permissions line must sit directly under an AGY_SKIP_PERMISSIONS check.
            skip_lines = [
                idx
                for idx, ln in enumerate(code_lines)
                if "--dangerously-skip-permissions" in ln
                and not ln.startswith("if ")
                and "_cl_has_flag" not in ln
            ]
            gated_opt_in = True
            for idx in skip_lines:
                prev_line = code_lines[idx - 1] if idx > 0 else ""
                if "AGY_SKIP_PERMISSIONS" not in prev_line:
                    gated_opt_in = False
                    break
            # Require login, logout, and usage inside the passthrough case arm alongside plugin.
            passthrough_arm = re.search(r"(?m)^\s*[^\n#]*\bplugin\b[^\n#]*\)", agy_body)
            has_auth_passthrough = bool(
                passthrough_arm
                and all(
                    re.search(rf"\b{sub}\b", passthrough_arm.group(0))
                    for sub in ("login", "logout", "usage")
                )
            )
            ok = gated_opt_in and has_auth_passthrough
            results.append(
                CheckResult(
                    "repo.shell_aliases_agy_zac",
                    ok,
                    "agy() omits default skip-permissions and passes login/logout/usage through"
                    if ok
                    else "agy() bypasses ZAC by default or misses login/logout/usage passthrough",
                )
            )
    except Exception as exc:
        results.append(CheckResult("repo.shell_aliases_agy_zac", False, str(exc)))

    try:
        alias_text = shell_aliases.read_text(encoding="utf-8")
        # Extract grok() so we fail if --agent injection returns or agent-host/leader passthrough drifts.
        grok_match = re.search(r"(?ms)^grok\(\)\s*\{(.*?)^\}", alias_text)
        if not grok_match:
            results.append(
                CheckResult("repo.shell_aliases_grok_no_agent", False, "grok() function missing")
            )
        else:
            grok_body = grok_match.group(1)
            code_lines = [
                ln.strip()
                for ln in grok_body.splitlines()
                if ln.strip() and not ln.lstrip().startswith("#")
            ]
            # Reject any code line injecting --agent via _cl_run or extra array assignment.
            injects_agent = any(
                "--agent cognitive-executor" in ln
                or re.search(r"(_cl_run\b.*--agent\b|extra\+?=\([^)]*--agent\b)", ln)
                for ln in code_lines
            )
            # Require agent-host and leader inside the passthrough case arm alongside mcp.
            passthrough_arm = re.search(r"(?m)^\s*[^\n#]*\bmcp\b[^\n#]*\)", grok_body)
            has_host_passthrough = bool(
                passthrough_arm
                and all(
                    re.search(rf"\b{re.escape(sub)}\b", passthrough_arm.group(0))
                    for sub in ("agent-host", "leader")
                )
            )
            ok = (not injects_agent) and has_host_passthrough
            results.append(
                CheckResult(
                    "repo.shell_aliases_grok_no_agent",
                    ok,
                    "grok() omits --agent injection and passes agent-host/leader through"
                    if ok
                    else "grok() injects --agent or misses agent-host/leader passthrough",
                )
            )
    except Exception as exc:
        results.append(CheckResult("repo.shell_aliases_grok_no_agent", False, str(exc)))
    return results


def _has_grok_mcp_policy(cfg: dict) -> bool:
    """Return True when Grok permission.rules includes both required tool='mcp' safety rules.

    Enforces `action="deny"` on `browser__browser_run_code_unsafe` and `action="ask"`
    on `memory__delete_memory`. Fails closed when `permission`, `permission.rules`, or
    any rule field is missing or has a non-string/unexpected type.
    """
    perm = cfg.get("permission")
    rules = perm.get("rules") if isinstance(perm, dict) else None
    if not isinstance(rules, list):
        return False
    normalized = {
        (action, tool, pattern)
        for rule in rules
        if isinstance(rule, dict)
        for action, tool, pattern in (
            (rule.get("action"), rule.get("tool"), rule.get("pattern")),
        )
        if isinstance(action, str) and isinstance(tool, str) and isinstance(pattern, str)
    }
    return (
        ("deny", "mcp", "browser__browser_run_code_unsafe") in normalized
        and ("ask", "mcp", "memory__delete_memory") in normalized
    )


def check_harnesses(repo_root: Path = REPO_ROOT) -> list[CheckResult]:
    """Verify all 8 harness bundles (including codex/muse scaffolds) meet invariants."""
    results: list[CheckResult] = []
    harnesses_dir = repo_root / "harnesses"
    for name in ALL_HARNESSES:
        hdir = harnesses_dir / f"cognitive-lead-{name}"
        exists = hdir.is_dir()
        results.append(
            CheckResult(
                f"harness.{name}.dir",
                exists,
                str(hdir.relative_to(repo_root)) if exists else "missing directory",
            )
        )
        if not exists:
            continue
        # Parse every JSON/TOML config file inside the bundle.
        for jf in sorted(hdir.rglob("*.json")):
            try:
                json.loads(jf.read_text(encoding="utf-8"))
            except Exception as exc:
                results.append(CheckResult(f"harness.{name}.json", False, f"{jf}: {exc}"))
        for tf in sorted(hdir.rglob("*.toml")):
            try:
                tomllib.loads(tf.read_text(encoding="utf-8"))
            except Exception as exc:
                results.append(CheckResult(f"harness.{name}.toml", False, f"{tf}: {exc}"))

    # Antigravity web timeout + rule text.
    try:
        agy_mcp = json.loads(
            (harnesses_dir / "cognitive-lead-agy" / "mcp_config.json").read_text(encoding="utf-8")
        )
        agy_web_t = agy_mcp.get("mcpServers", {}).get("web", {}).get("timeoutSeconds")
        results.append(
            CheckResult(
                "harness.agy.web_timeout",
                agy_web_t == 960,
                f"timeoutSeconds={agy_web_t}",
            )
        )
    except Exception as exc:
        results.append(CheckResult("harness.agy.web_timeout", False, str(exc)))

    # OpenCode V2 schema + blowsh timeout.
    try:
        oc_tpl = json.loads(
            (harnesses_dir / "cognitive-lead-opencode" / "opencode.json.template").read_text(
                encoding="utf-8"
            )
        )
        oc_servers = oc_tpl.get("mcp", {}).get("servers", {})
        oc_blowsh_t = oc_servers.get("blowsh", {}).get("timeout", {}).get("execution")
        results.append(
            CheckResult(
                "harness.opencode.v2_schema",
                isinstance(oc_servers, dict)
                and "custom_context" in oc_servers
                and oc_blowsh_t == 960000,
                f"servers={len(oc_servers)}, blowsh.execution={oc_blowsh_t}",
            )
        )
    except Exception as exc:
        results.append(CheckResult("harness.opencode.v2_schema", False, str(exc)))

    # Grok TOML invariants + web timeout.
    try:
        grok_cfg = tomllib.loads(
            (harnesses_dir / "cognitive-lead-grok" / "config.toml.template").read_text(
                encoding="utf-8"
            )
        )
        grok_ok = (
            grok_cfg.get("compat", {}).get("cursor", {}).get("hooks") is False
            and grok_cfg.get("features", {}).get("cursor_hook_entries") is False
            and grok_cfg.get("agent", {}).get("name") == "cognitive-executor"
            and grok_cfg.get("mcp_servers", {}).get("web", {}).get("tool_timeout_sec") == 960
            and _has_grok_mcp_policy(grok_cfg)
        )
        results.append(
            CheckResult("harness.grok.invariants", grok_ok, "cursor_hook_entries/agent/timeout/mcp_policy")
        )
    except Exception as exc:
        results.append(CheckResult("harness.grok.invariants", False, str(exc)))

    # Gemini extension timeout + no forbidden ~/.gemini/skills/ reference.
    try:
        gem_ext = json.loads(
            (harnesses_dir / "cognitive-lead-gemini" / "gemini-extension.json").read_text(
                encoding="utf-8"
            )
        )
        gem_web_t = gem_ext.get("mcpServers", {}).get("web", {}).get("timeout")
        gem_md = (harnesses_dir / "cognitive-lead-gemini" / "GEMINI.md").read_text(encoding="utf-8")
        gem_md_ok = "Extension `skills/` only" in gem_md and "Extension skills +" not in gem_md
        results.append(
            CheckResult(
                "harness.gemini.invariants",
                gem_web_t == 960000 and gem_md_ok,
                f"web.timeout={gem_web_t}, clean_gemini_md={gem_md_ok}",
            )
        )
    except Exception as exc:
        results.append(CheckResult("harness.gemini.invariants", False, str(exc)))

    # Claude Brain launcher includes --disallowedTools "mcp__*".
    try:
        claude_sh = (
            harnesses_dir / "cognitive-lead-claude" / "scripts" / "launch-brain.sh"
        ).read_text(encoding="utf-8")
        results.append(
            CheckResult(
                "harness.claude.disallowed_tools",
                '--disallowedTools "mcp__*"' in claude_sh,
                "present" if '--disallowedTools "mcp__*"' in claude_sh else "missing",
            )
        )
    except Exception as exc:
        results.append(CheckResult("harness.claude.disallowed_tools", False, str(exc)))

    # Stale "Manual or Automatic" rule wording check across active rules.
    for rel in (
        "cognitive-lead-agy/rules/antigravity-hands.md",
        "cognitive-lead-cursor/rules/cursor-hands.mdc",
        "cognitive-lead-gemini/GEMINI.md",
    ):
        try:
            txt = (harnesses_dir / rel).read_text(encoding="utf-8")
            ok = "Manual or Automatic" not in txt
            results.append(
                CheckResult(
                    f"harness.rule.{rel.split('/')[0]}",
                    ok,
                    "no stale Automatic wording" if ok else "found 'Manual or Automatic'",
                )
            )
        except Exception as exc:
            results.append(CheckResult(f"harness.rule.{rel.split('/')[0]}", False, str(exc)))
    return results


def check_service_units(repo_root: Path = REPO_ROOT) -> list[CheckResult]:
    """Validate systemd, launchd plist, and Windows XML service definitions."""
    results: list[CheckResult] = []
    services_dir = repo_root / "services"

    for unit in sorted(services_dir.glob("*.service")):
        text = unit.read_text(encoding="utf-8")
        has_nvm_pin = ".nvm/versions/node/v" in text
        results.append(
            CheckResult(
                f"unit.{unit.name}.no_nvm_pin",
                not has_nvm_pin,
                "ok" if not has_nvm_pin else "hardcoded .nvm/versions/node/v path",
            )
        )
        # Ensure any explicit --host binds loopback only.
        hosts = re.findall(r"--host(?:=|\s+)([A-Za-z0-9.:-]+)", text)
        bad_hosts = [h for h in hosts if h not in {"127.0.0.1", "localhost", "::1"}]
        if bad_hosts:
            results.append(
                CheckResult(f"unit.{unit.name}.loopback", False, f"non-loopback hosts={bad_hosts}")
            )
    for plist_path in sorted((services_dir / "launchd").glob("*.plist")):
        try:
            with plist_path.open("rb") as fh:
                plistlib.load(fh)
            results.append(CheckResult(f"launchd.{plist_path.name}", True, "valid plist"))
        except Exception as exc:
            results.append(CheckResult(f"launchd.{plist_path.name}", False, str(exc)))

    for xml_path in sorted((services_dir / "windows").glob("*.xml")):
        try:
            raw_xml = xml_path.read_text(encoding="utf-8")
            # Git stores the template as UTF-8 while keeping encoding="UTF-16" for schtasks.
            ET.fromstring(raw_xml.replace('encoding="UTF-16"', 'encoding="UTF-8"', 1))
            results.append(CheckResult(f"windows.{xml_path.name}", True, "valid xml"))
        except Exception as exc:
            results.append(CheckResult(f"windows.{xml_path.name}", False, str(exc)))

    return results


def check_offline_scripts(
    repo_root: Path = REPO_ROOT,
    *,
    run_cmd: RunCmdFn = _default_run_cmd,
) -> list[CheckResult]:
    """Run fast read-only repository check scripts."""
    commands = [
        ("script.check_docs_sync", [sys.executable, "scripts/check_docs_sync.py"]),
        (
            "script.build_antigravity_plugin_check",
            [sys.executable, "scripts/build_antigravity_plugin.py", "--check"],
        ),
        (
            "script.assemble_system_prompt_check",
            [sys.executable, "scripts/prompt-build/assemble_system_prompt.py", "--check"],
        ),
        ("script.bash_n_acp_hands", ["bash", "-n", "scripts/acp-hands.sh"]),
        ("script.bash_n_shell_aliases", ["bash", "-n", "scripts/shell-aliases.sh"]),
    ]
    results: list[CheckResult] = []
    for name, argv in commands:
        proc = run_cmd(argv, cwd=repo_root)
        ok = proc.returncode == 0
        detail = (proc.stdout or proc.stderr).strip().splitlines()
        results.append(CheckResult(name, ok, detail[0] if detail else f"exit={proc.returncode}"))
    return results


def check_systemd_units(
    units: tuple[str, ...] = SYSTEMD_UNITS,
    *,
    run_cmd: RunCmdFn = _default_run_cmd,
) -> list[CheckResult]:
    """Verify every systemd user unit is active/running without crash-looping."""
    results: list[CheckResult] = []
    bad_substates = {"auto-restart", "failed", "dead"}
    for unit in units:
        proc = run_cmd(
            [
                "systemctl",
                "--user",
                "show",
                "-p",
                "ActiveState,SubState,NRestarts,Result",
                f"{unit}.service",
            ]
        )
        if proc.returncode != 0:
            results.append(
                CheckResult(f"systemd.{unit}", False, proc.stderr.strip() or f"exit={proc.returncode}")
            )
            continue
        kv = _parse_kv(proc.stdout)
        active = kv.get("ActiveState", "")
        sub = kv.get("SubState", "")
        result = kv.get("Result", "")
        restarts = kv.get("NRestarts", "0")
        ok = active == "active" and sub == "running" and result in {"success", ""}
        results.append(
            CheckResult(
                f"systemd.{unit}",
                ok,
                f"ActiveState={active} SubState={sub} NRestarts={restarts} Result={result}",
            )
        )
    return results


def check_loopback_ports(
    ports: tuple[int, ...] = LOOPBACK_PORTS,
    *,
    probe_port: ProbePortFn = _default_probe_port,
) -> list[CheckResult]:
    """Check loopback TCP reachability for every HQ singleton HTTP service."""
    results: list[CheckResult] = []
    for port in ports:
        ok = probe_port("127.0.0.1", port, 2.0)
        results.append(CheckResult(f"port.127.0.0.1:{port}", ok, "listening" if ok else "unreachable"))
    return results


def check_retired_relay_absent(
    repo_root: Path = REPO_ROOT,
    home: Optional[Path] = None,
    *,
    include_repo: bool = True,
    include_host: bool = True,
) -> list[CheckResult]:
    """Verify retired `mcp-brain-bridge`, mode switch, and relay token artifacts are absent."""
    home_dir = home or Path.home()
    results: list[CheckResult] = []
    if include_repo:
        repo_targets = (
            ("repo.absent.cognitive_mode_json", repo_root / ".opencode" / "cognitive-mode.json"),
            ("repo.absent.mcp_brain_bridge", repo_root / "mcp-brain-bridge"),
            ("repo.absent.mcp_brain_service", repo_root / "services" / "mcp-brain.service"),
            ("repo.absent.brain_orchestration", repo_root / "skill-templates" / "brain-orchestration"),
        )
        for name, path in repo_targets:
            exists = path.exists() or path.is_symlink()
            results.append(CheckResult(name, not exists, "absent" if not exists else f"unexpected: {path}"))
        env_example = repo_root / ".env.example"
        if env_example.is_file():
            # Catch any active or commented retired BRAIN_* or COGNITIVE_MODE key assignment
            # plus retired bridge/relay identifiers or port 8105.
            retired_key_re = re.compile(r"^\s*#?\s*(BRAIN_[A-Z0-9_]+|COGNITIVE_MODE)\s*=")
            retired_substrings = ("mcp-brain-bridge", "brain_turn", "relay_v2", "MCP_PORT=8105")
            bad_lines: list[str] = []
            for idx, line in enumerate(
                env_example.read_text(encoding="utf-8", errors="replace").splitlines(),
                start=1,
            ):
                key_match = retired_key_re.match(line)
                if key_match:
                    bad_lines.append(f"L{idx}:{key_match.group(1)}")
                for tok in retired_substrings:
                    if tok in line:
                        bad_lines.append(f"L{idx}:{tok}")
            results.append(
                CheckResult(
                    "repo.env_example.no_retired_brain_keys",
                    not bad_lines,
                    "clean" if not bad_lines else f"retired keys present: {', '.join(bad_lines[:5])}",
                )
            )
    if include_host:
        host_targets = (
            ("host.absent.mcp_brain_bridge", home_dir / ".config" / "opencode" / "mcp-brain-bridge"),
            ("host.absent.relay_token", home_dir / ".config" / "opencode" / "brain-viewer-relay.token"),
            ("host.absent.mcp_brain_service", home_dir / ".config" / "systemd" / "user" / "mcp-brain.service"),
        )
        for name, path in host_targets:
            exists = path.exists() or path.is_symlink()
            results.append(CheckResult(name, not exists, "absent" if not exists else f"unexpected: {path}"))
        retired_skill_dirs = (
            home_dir / ".config" / "opencode" / "skills" / "brain-orchestration",
            home_dir / ".gemini" / "config" / "plugins" / "cognitive-lead" / "skills" / "brain-orchestration",
            home_dir / ".cursor" / "skills" / "brain-orchestration",
            home_dir / ".grok" / "skills" / "brain-orchestration",
        )
        found_dirs = [str(p) for p in retired_skill_dirs if p.exists() or p.is_symlink()]
        results.append(
            CheckResult(
                "host.absent.brain_orchestration",
                not found_dirs,
                "absent" if not found_dirs else f"unexpected: {', '.join(found_dirs)}",
            )
        )
    return results


def check_host_drift(
    repo_root: Path = REPO_ROOT,
    *,
    home: Optional[Path] = None,
) -> list[CheckResult]:
    """Verify live host Brain launchers, shell strategy parity, and no orphan web-shell copies.

    Read-only drift checks designed to catch host-side omissions missed by repo-only
    harness validation:
    1. ``~/.config/claude-brain/scripts/launch-brain.sh`` exists, is executable,
       enforces ``--disallowedTools "mcp__*"``, and matches repo bytes when present.
    2. ``~/.config/opencode/opencode-shell-strategy.md`` matches repo bytes.
    3. ``~/.config/opencode-brain/agents/cognitive-brain.md`` (and its optional
       ``.opencode/agents/cognitive-brain.md`` mirror) matches repo bytes.
    4. ``~/.config/opencode/scripts/`` contains zero stale ``web-shell*`` copies.
    """
    home_dir = home or Path.home()
    results: list[CheckResult] = []

    # 1. Claude Brain launcher: exists, executable, --disallowedTools flag, and byte parity.
    claude_host = home_dir / ".config" / "claude-brain" / "scripts" / "launch-brain.sh"
    claude_repo = repo_root / "harnesses" / "cognitive-lead-claude" / "scripts" / "launch-brain.sh"
    if not claude_host.is_file():
        results.append(CheckResult("host.claude_brain.launcher", False, f"missing: {claude_host}"))
    else:
        is_exec = os.access(claude_host, os.X_OK)
        host_bytes = claude_host.read_bytes()
        has_flag = b'--disallowedTools "mcp__*"' in host_bytes
        parity_ok = (not claude_repo.is_file()) or (host_bytes == claude_repo.read_bytes())
        ok = is_exec and has_flag and parity_ok
        detail = f"exec={is_exec}, disallowed_tools={has_flag}, parity={parity_ok}"
        results.append(CheckResult("host.claude_brain.launcher", ok, detail))

    # 2. OpenCode shell strategy parity against docs/opencode-shell-strategy.md.
    strat_host = home_dir / ".config" / "opencode" / "opencode-shell-strategy.md"
    strat_repo = repo_root / "docs" / "opencode-shell-strategy.md"
    if not strat_host.is_file():
        results.append(
            CheckResult("host.opencode.shell_strategy_parity", False, f"missing: {strat_host}")
        )
    elif not strat_repo.is_file():
        results.append(
            CheckResult("host.opencode.shell_strategy_parity", False, f"missing repo source: {strat_repo}")
        )
    else:
        ok = strat_host.read_bytes() == strat_repo.read_bytes()
        results.append(
            CheckResult(
                "host.opencode.shell_strategy_parity",
                ok,
                "in sync" if ok else f"drift vs {strat_repo.name}",
            )
        )

    # 3. OpenCode Brain agent parity (primary + optional .opencode mirror).
    brain_repo = repo_root / "harnesses" / "cognitive-lead-opencode" / "agents" / "cognitive-brain.md"
    brain_primary = home_dir / ".config" / "opencode-brain" / "agents" / "cognitive-brain.md"
    brain_mirror = home_dir / ".config" / "opencode-brain" / ".opencode" / "agents" / "cognitive-brain.md"
    if not brain_repo.is_file():
        results.append(
            CheckResult("host.opencode_brain.agent_parity", False, f"missing repo source: {brain_repo}")
        )
    elif not brain_primary.is_file():
        results.append(
            CheckResult("host.opencode_brain.agent_parity", False, f"missing: {brain_primary}")
        )
    else:
        repo_bytes = brain_repo.read_bytes()
        primary_ok = brain_primary.read_bytes() == repo_bytes
        mirror_ok = (not brain_mirror.is_file()) or (brain_mirror.read_bytes() == repo_bytes)
        ok = primary_ok and mirror_ok
        results.append(
            CheckResult(
                "host.opencode_brain.agent_parity",
                ok,
                "in sync" if ok else f"primary_ok={primary_ok}, mirror_ok={mirror_ok}",
            )
        )

    # 4. Absence of stale orphan ~/.config/opencode/scripts/web-shell* copies.
    scripts_dir = home_dir / ".config" / "opencode" / "scripts"
    orphans = sorted(p.name for p in scripts_dir.glob("web-shell*")) if scripts_dir.is_dir() else []
    results.append(
        CheckResult(
            "host.opencode.no_orphan_web_shell",
            not orphans,
            "absent" if not orphans else f"stale copies: {', '.join(orphans)}",
        )
    )
    return results


def check_host_clis_and_installs(
    repo_root: Path = REPO_ROOT,
    *,
    home: Optional[Path] = None,
    which_fn: WhichFn = shutil.which,
    run_cmd: RunCmdFn = _default_run_cmd,
) -> list[CheckResult]:
    """Verify active CLI binaries, Cursor CLI identity, global skill hygiene, and ACP dry-run wrappers."""
    home_dir = home or Path.home()
    results: list[CheckResult] = []
    # Include standard user bin paths in PATH for non-login shells.
    extra_bins = [
        str(home_dir / ".local" / "bin"),
        str(home_dir / ".opencode" / "bin"),
    ]
    env = dict(os.environ)
    env["PATH"] = ":".join(extra_bins + [env.get("PATH", "")])

    for target, binary in ACTIVE_CLIS:
        found = which_fn(binary) or next(
            (
                str(Path(b) / binary)
                for b in extra_bins
                if (Path(b) / binary).is_file() and os.access(Path(b) / binary, os.X_OK)
            ),
            None,
        )
        results.append(CheckResult(f"cli.{binary}", bool(found), found or "not found in PATH"))
        if target == "cursor" and found:
            # Reject Grok-shadowed symlinks on realpath before invoking --version.
            path_error = _cursor_agent_path_error(found)
            if path_error is not None:
                ident_ok, ident_detail = False, path_error
            else:
                ver_proc = run_cmd([found, "--version"], cwd=repo_root, env=env)
                version_text = f"{ver_proc.stdout or ''}{ver_proc.stderr or ''}"
                if ver_proc.returncode != 0:
                    ident_ok, ident_detail = False, (
                        version_text.strip()
                        or f"cursor-agent --version exit={ver_proc.returncode}"
                    )
                else:
                    ident_ok, ident_detail = _cursor_agent_identity(found, version_text)
            results.append(
                CheckResult("cli.cursor-agent.identity", ident_ok, ident_detail)
            )
        dry_env = dict(env)
        dry_env["CL_DRY_RUN"] = "1"
        proc = run_cmd(["bash", "scripts/acp-hands.sh", "serve", target], cwd=repo_root, env=dry_env)
        results.append(
            CheckResult(
                f"acp.dry_run.{target}",
                proc.returncode == 0,
                proc.stdout.strip() or proc.stderr.strip(),
            )
        )

    gem_ext = home_dir / ".gemini" / "extensions" / "cognitive-lead-gemini"
    gem_ok = gem_ext.exists() and (gem_ext / "prompts" / "brain.md").is_file()
    results.append(
        CheckResult(
            "install.gemini_extension",
            gem_ok,
            str(gem_ext) if gem_ok else "missing extension or prompts/brain.md",
        )
    )
    for forbidden in (home_dir / ".gemini" / "skills", home_dir / ".agents" / "skills"):
        results.append(
            CheckResult(
                f"install.absent.{forbidden.parent.name}_{forbidden.name}",
                not forbidden.exists(),
                "absent" if not forbidden.exists() else f"unexpected dir: {forbidden}",
            )
        )
    grok_cfg_path = home_dir / ".grok" / "config.toml"
    if grok_cfg_path.is_file():
        try:
            grok_cfg = tomllib.loads(grok_cfg_path.read_text(encoding="utf-8"))
            agent_name = grok_cfg.get("agent", {}).get("name")
            cursor_hooks = grok_cfg.get("compat", {}).get("cursor", {}).get("hooks")
            cursor_entries = grok_cfg.get("features", {}).get("cursor_hook_entries")
            mcp_servers = grok_cfg.get("mcp_servers", {})
            web_timeout = mcp_servers.get("web", {}).get("tool_timeout_sec")
            has_stale_bv = "brain-viewer" in mcp_servers
            has_mcp_policy = _has_grok_mcp_policy(grok_cfg)
            grok_cfg_ok = (
                agent_name == "cognitive-executor"
                and cursor_hooks is False
                and cursor_entries is False
                and not isinstance(web_timeout, bool)
                and isinstance(web_timeout, (int, float))
                and math.isfinite(web_timeout)
                and web_timeout >= 960
                and not has_stale_bv
                and has_mcp_policy
            )
            results.append(
                CheckResult(
                    "install.grok_config",
                    grok_cfg_ok,
                    f"agent={agent_name!r}, cursor_hooks={cursor_hooks}, "
                    f"cursor_entries={cursor_entries}, web_timeout={web_timeout}, "
                    f"stale_brain_viewer={has_stale_bv}, mcp_policy={has_mcp_policy}",
                )
            )
        except Exception as exc:
            results.append(CheckResult("install.grok_config", False, str(exc)))
    grok_dir = home_dir / ".grok"
    if (grok_dir / "hooks").is_dir() or grok_cfg_path.is_file():
        results.append(_check_grok_hooks_install(grok_dir))
    return results


def _check_grok_hooks_install(grok_dir: Path) -> CheckResult:
    """Verify installed Grok ZAC hooks cover run_terminal_command/run_terminal_cmd without legacy drift.

    Checks `~/.grok/hooks/zac_guard.json` matcher, executable `~/.grok/hooks/zac_guard_grok.py`,
    and any legacy `~/.grok/scripts/zac_guard_grok.py` copy so stale 4-tool shadows fail closed.
    """
    required_tools = ("run_terminal_command", "run_terminal_cmd")
    hooks_json_path = grok_dir / "hooks" / "zac_guard.json"
    hooks_py_path = grok_dir / "hooks" / "zac_guard_grok.py"
    legacy_py_path = grok_dir / "scripts" / "zac_guard_grok.py"

    json_ok = False
    if hooks_json_path.is_file():
        try:
            parsed = json.loads(hooks_json_path.read_text(encoding="utf-8"))
            pre_hooks = (
                parsed.get("hooks", {}).get("PreToolUse")
                if isinstance(parsed, dict) and isinstance(parsed.get("hooks"), dict)
                else None
            )
            if isinstance(pre_hooks, list):
                for entry in pre_hooks:
                    matcher = entry.get("matcher") if isinstance(entry, dict) else None
                    if isinstance(matcher, str):
                        tokens = set(matcher.split("|"))
                        if all(tok in tokens for tok in required_tools):
                            json_ok = True
                            break
        except Exception:
            json_ok = False

    hook_py_ok = False
    hook_exec = False
    if hooks_py_path.is_file():
        hook_exec = os.access(hooks_py_path, os.X_OK)
        try:
            hook_text = hooks_py_path.read_text(encoding="utf-8")
            hook_py_ok = all(tok in hook_text for tok in required_tools)
        except OSError:
            hook_py_ok = False

    legacy_scripts_ok = True
    if legacy_py_path.exists():
        legacy_scripts_ok = False
        if legacy_py_path.is_file() and os.access(legacy_py_path, os.X_OK):
            try:
                legacy_text = legacy_py_path.read_text(encoding="utf-8")
                legacy_scripts_ok = all(tok in legacy_text for tok in required_tools)
            except OSError:
                legacy_scripts_ok = False

    ok = json_ok and hook_py_ok and hook_exec and legacy_scripts_ok
    return CheckResult(
        "install.grok_hooks",
        ok,
        f"json_ok={json_ok}, hook_py_ok={hook_py_ok}, "
        f"hook_exec={hook_exec}, legacy_scripts_ok={legacy_scripts_ok}",
    )


def check_brain_viewer_unit_path(
    repo_root: Path = REPO_ROOT,
    *,
    home: Optional[Path] = None,
    which_fn: Optional[Callable[[str, str], Optional[str]]] = None,
) -> list[CheckResult]:
    """Verify every Brain harness CLI and `node` resolves under `brain-viewer.service` PATH."""
    home_dir = home or Path.home()
    unit_path = repo_root / "services" / "brain-viewer.service"
    try:
        text = unit_path.read_text(encoding="utf-8")
    except Exception as exc:
        return [CheckResult("unit_path.brain_viewer", False, str(exc))]
    m = re.search(r"^Environment=PATH=(.+)$", text, flags=re.MULTILINE)
    if not m:
        return [CheckResult("unit_path.brain_viewer", False, "missing Environment=PATH in brain-viewer.service")]
    unit_env_path = m.group(1).strip().replace("%h", str(home_dir))
    resolver = which_fn or (lambda cmd, path_val: shutil.which(cmd, path=path_val))
    results: list[CheckResult] = []
    for binary in ("opencode", "agy", "grok", "gemini", "node"):
        resolved = resolver(binary, unit_env_path)
        results.append(
            CheckResult(
                f"unit_path.brain_viewer.{binary}",
                bool(resolved),
                resolved or f"missing under PATH={unit_env_path}",
            )
        )
    return results


def run_suite(
    *,
    offline: bool = False,
    with_pytest: bool = False,
    repo_root: Path = REPO_ROOT,
) -> list[CheckResult]:
    """Run offline checks, plus optional live host checks and pytest."""
    results: list[CheckResult] = []
    results.extend(check_repo_configs(repo_root))
    results.extend(check_harnesses(repo_root))
    results.extend(check_service_units(repo_root))
    results.extend(check_offline_scripts(repo_root))

    if not offline:
        results.extend(check_systemd_units())
        results.extend(check_loopback_ports())
        results.extend(
            check_retired_relay_absent(
                repo_root,
                include_repo=False,
                include_host=True,
            )
        )
        results.extend(check_brain_viewer_unit_path(repo_root))
        results.extend(check_host_drift(repo_root))
        results.extend(check_host_clis_and_installs(repo_root))

    if with_pytest:
        ctx_py = repo_root / "mcp-context-server" / ".venv" / "bin" / "python"
        py = str(ctx_py) if ctx_py.is_file() else sys.executable
        proc = _default_run_cmd(
            [py, "-m", "pytest", "tests/", "mcp-lint-server/tests/", "-q"],
            cwd=repo_root,
        )
        tail = proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else f"exit={proc.returncode}"
        results.append(CheckResult("pytest.full", proc.returncode == 0, tail))
    return results


def main(argv: Optional[list[str]] = None) -> int:
    """CLI entrypoint for `scripts/smoke_test_setup.py`."""
    parser = argparse.ArgumentParser(description="Cognitive Lead HQ setup smoke test suite")
    parser.add_argument("--offline", action="store_true", help="Skip live systemd/port/CLI checks")
    parser.add_argument("--with-pytest", action="store_true", help="Also run full pytest suites")
    parser.add_argument("--json", action="store_true", help="Emit JSON results")
    args = parser.parse_args(argv)

    results = run_suite(offline=args.offline, with_pytest=args.with_pytest)
    failed = [r for r in results if not r.ok]

    if args.json:
        print(json.dumps({"ok": not failed, "results": [asdict(r) for r in results]}, indent=2))
    else:
        for r in results:
            badge = "PASS" if r.ok else "FAIL"
            print(f"[{badge}] {r.name}: {r.detail}")
        print(f"Summary: {len(results) - len(failed)}/{len(results)} passed")
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
