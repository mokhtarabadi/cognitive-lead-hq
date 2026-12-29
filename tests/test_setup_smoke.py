"""Offline regression tests for service units, all 8 harnesses, and smoke_test_setup.py."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import json
import re
import subprocess
import sys
import tomllib

REPO = Path(__file__).resolve().parent.parent


def _load_smoke_module():
    path = REPO / "scripts" / "smoke_test_setup.py"
    spec = importlib.util.spec_from_file_location("smoke_test_setup", path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules["smoke_test_setup"] = mod
    spec.loader.exec_module(mod)
    return mod


def test_all_service_units_and_templates_valid():
    """All systemd, launchd plist, and Windows XML templates validate cleanly."""
    mod = _load_smoke_module()
    results = mod.check_service_units(REPO)
    failures = [r for r in results if not r.ok]
    assert not failures, failures


def test_all_eight_harnesses_including_scaffolds_pass():
    """All 8 harness bundles (including codex and muse) satisfy structural invariants."""
    mod = _load_smoke_module()
    results = mod.check_harnesses(REPO)
    failures = [r for r in results if not r.ok]
    assert not failures, failures


def test_check_systemd_units_catches_grok_crash_loop():
    """Healthy units pass while activating/auto-restart crash-loops fail loudly."""
    mod = _load_smoke_module()

    def fake_healthy(argv, **_kwargs):
        return subprocess.CompletedProcess(
            argv,
            0,
            stdout="ActiveState=active\nSubState=running\nNRestarts=0\nResult=success\n",
            stderr="",
        )

    ok_res = mod.check_systemd_units(("acp-grok",), run_cmd=fake_healthy)
    assert len(ok_res) == 1 and ok_res[0].ok

    def fake_crash_loop(argv, **_kwargs):
        return subprocess.CompletedProcess(
            argv,
            0,
            stdout="ActiveState=activating\nSubState=auto-restart\nNRestarts=11923\nResult=exit-code\n",
            stderr="",
        )

    bad_res = mod.check_systemd_units(("acp-grok",), run_cmd=fake_crash_loop)
    assert len(bad_res) == 1 and not bad_res[0].ok
    assert "auto-restart" in bad_res[0].detail


def test_smoke_test_setup_offline_cli_exits_zero():
    """End-to-end `scripts/smoke_test_setup.py --offline` passes with exit code 0."""
    proc = subprocess.run(
        [sys.executable, str(REPO / "scripts" / "smoke_test_setup.py"), "--offline"],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr


def test_check_harnesses_returns_failures_on_missing_or_corrupt_files(tmp_path):
    """Missing/corrupt harness configs yield failed CheckResult rows instead of raising."""
    mod = _load_smoke_module()
    bad_repo = tmp_path / "repo"
    agy_dir = bad_repo / "harnesses" / "cognitive-lead-agy"
    agy_dir.mkdir(parents=True)
    (agy_dir / "mcp_config.json").write_text("{corrupt", encoding="utf-8")
    results = mod.check_harnesses(bad_repo)
    assert any(not r.ok and r.name == "harness.agy.json" for r in results)
    assert any(not r.ok and r.name == "harness.agy.web_timeout" for r in results)
    assert any(not r.ok and r.name == "harness.opencode.v2_schema" for r in results)


def test_check_relay_hygiene_negative_and_boundary_cases(tmp_path):
    """Cover missing token, symlinks (regular & dangling), bad perms, comments, and conflicts."""
    import os

    mod = _load_smoke_module()
    repo = tmp_path / "repo"
    (repo / ".opencode").mkdir(parents=True)
    (repo / ".opencode" / "cognitive-mode.json").write_text(
        '{"mode":"relay"}', encoding="utf-8"
    )
    home = tmp_path / "home"
    tok_dir = home / ".config" / "opencode"
    tok_dir.mkdir(parents=True)
    tok = tok_dir / "brain-viewer-relay.token"

    # Missing token.
    res = {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}
    assert not res["relay.token"].ok

    # Dangling symlink.
    tok.symlink_to(tmp_path / "does-not-exist")
    res = {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}
    assert not res["relay.token"].ok and "symlink" in res["relay.token"].detail
    tok.unlink()

    # Regular symlink.
    real_tok = tmp_path / "real.token"
    real_tok.write_text("secret", encoding="utf-8")
    os.chmod(real_tok, 0o600)
    tok.symlink_to(real_tok)
    res = {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}
    assert not res["relay.token"].ok and "symlink" in res["relay.token"].detail
    tok.unlink()

    # Bad mode 0o644 fails; 0o600 passes.
    tok.write_text("secret", encoding="utf-8")
    os.chmod(tok, 0o644)
    assert not {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}[
        "relay.token"
    ].ok
    os.chmod(tok, 0o600)
    assert {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}[
        "relay.token"
    ].ok

    # Override conflict checks: commented passes, active manual/automatic fail.
    ov_dir = home / ".config" / "systemd" / "user" / "mcp-brain.service.d"
    ov_dir.mkdir(parents=True)
    ov = ov_dir / "override.conf"
    ov.write_text(
        '[Service]\n# Environment="COGNITIVE_MODE=manual"\n', encoding="utf-8"
    )
    assert {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}[
        "relay.override_conflict"
    ].ok
    for val in ("manual", "automatic"):
        ov.write_text(
            f'[Service]\nEnvironment="COGNITIVE_MODE={val}"\n', encoding="utf-8"
        )
        assert not {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}[
            "relay.override_conflict"
        ].ok

    # Corrupt cognitive-mode.json fails cleanly.
    (repo / ".opencode" / "cognitive-mode.json").write_text("{bad", encoding="utf-8")
    assert not {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}[
        "relay.override_conflict"
    ].ok


def test_check_loopback_ports_reachable_and_unreachable():
    mod = _load_smoke_module()
    assert all(
        r.ok for r in mod.check_loopback_ports((8101,), probe_port=lambda *_: True)
    )
    assert not all(
        r.ok for r in mod.check_loopback_ports((8101,), probe_port=lambda *_: False)
    )


def test_check_host_clis_and_installs_security_boundaries(tmp_path):
    mod = _load_smoke_module()
    home = tmp_path / "home"
    local_bin = home / ".local" / "bin"
    local_bin.mkdir(parents=True)
    # Non-executable regular file must be rejected.
    non_exec = local_bin / "agy"
    non_exec.write_text("#!/bin/sh\n", encoding="utf-8")
    non_exec.chmod(0o644)
    # Forbidden ~/.gemini/skills directory must fail.
    (home / ".gemini" / "skills").mkdir(parents=True)
    # Valid symlinked extension with prompts/brain.md must pass.
    ext_target = tmp_path / "ext-src"
    (ext_target / "prompts").mkdir(parents=True)
    (ext_target / "prompts" / "brain.md").write_text("ok", encoding="utf-8")
    ext_link = home / ".gemini" / "extensions" / "cognitive-lead-gemini"
    ext_link.parent.mkdir(parents=True)
    ext_link.symlink_to(ext_target)

    def fake_run(argv, **_kwargs):
        return subprocess.CompletedProcess(argv, 0, stdout="ok", stderr="")

    results = {
        r.name: r
        for r in mod.check_host_clis_and_installs(
            REPO, home=home, which_fn=lambda _: None, run_cmd=fake_run
        )
    }
    assert not results["cli.agy"].ok
    assert not results["install.absent..gemini_skills"].ok
    assert results["install.gemini_extension"].ok


def test_check_host_clis_rejects_grok_shadowed_cursor_agent(tmp_path):
    """Presence of cursor-agent is not enough when --version reports Grok."""
    mod = _load_smoke_module()
    home = tmp_path / "home"
    local_bin = home / ".local" / "bin"
    local_bin.mkdir(parents=True)
    cursor_bin = local_bin / "cursor-agent"
    cursor_bin.write_text("#!/bin/sh\n", encoding="utf-8")
    cursor_bin.chmod(0o755)

    def which_fn(name):
        return str(cursor_bin) if name == "cursor-agent" else None

    def fake_run(argv, **_kwargs):
        if argv[-1] == "--version":
            return subprocess.CompletedProcess(
                argv, 0, stdout="grok 2.0.31 (deadbeef) [unified]\n", stderr=""
            )
        return subprocess.CompletedProcess(argv, 0, stdout="ok", stderr="")

    results = {
        r.name: r
        for r in mod.check_host_clis_and_installs(
            REPO, home=home, which_fn=which_fn, run_cmd=fake_run
        )
    }
    assert results["cli.cursor-agent"].ok
    assert "cli.cursor-agent.identity" in results
    assert not results["cli.cursor-agent.identity"].ok
    assert "Grok" in results["cli.cursor-agent.identity"].detail


def test_check_host_clis_accepts_standalone_cursor_cli_identity(tmp_path):
    """A Cursor CLI version string must pass the cursor-agent identity check."""
    mod = _load_smoke_module()
    home = tmp_path / "home"
    local_bin = home / ".local" / "bin"
    local_bin.mkdir(parents=True)
    cursor_bin = local_bin / "cursor-agent"
    cursor_bin.write_text("#!/bin/sh\n", encoding="utf-8")
    cursor_bin.chmod(0o755)

    def which_fn(name):
        return str(cursor_bin) if name == "cursor-agent" else None

    def fake_run(argv, **_kwargs):
        if argv[-1] == "--version":
            return subprocess.CompletedProcess(
                argv, 0, stdout="2026.12.04-3564be9\n", stderr=""
            )
        return subprocess.CompletedProcess(argv, 0, stdout="ok", stderr="")

    results = {
        r.name: r
        for r in mod.check_host_clis_and_installs(
            REPO, home=home, which_fn=which_fn, run_cmd=fake_run
        )
    }
    assert results["cli.cursor-agent.identity"].ok


def test_check_host_clis_rejects_grok_symlink_without_executing_version(tmp_path):
    """A cursor-agent symlink to Grok must fail closed on realpath before running --version."""
    mod = _load_smoke_module()
    home = tmp_path / "home"
    grok_target = home / ".grok" / "bin" / "agent-host"
    grok_target.parent.mkdir(parents=True)
    grok_target.write_text("#!/bin/sh\n", encoding="utf-8")
    grok_target.chmod(0o755)
    local_bin = home / ".local" / "bin"
    local_bin.mkdir(parents=True)
    cursor_link = local_bin / "cursor-agent"
    cursor_link.symlink_to(grok_target)

    def which_fn(name):
        return str(cursor_link) if name == "cursor-agent" else None

    def fake_run(argv, **_kwargs):
        if argv[-1] == "--version":
            raise AssertionError("must not invoke --version on a Grok-shadowed symlink")
        return subprocess.CompletedProcess(argv, 0, stdout="ok", stderr="")

    results = {
        r.name: r
        for r in mod.check_host_clis_and_installs(
            REPO, home=home, which_fn=which_fn, run_cmd=fake_run
        )
    }
    assert results["cli.cursor-agent"].ok
    assert not results["cli.cursor-agent.identity"].ok
    assert (
        "Grok-shadowed cursor-agent path" in results["cli.cursor-agent.identity"].detail
    )


def test_check_host_clis_rejects_nonzero_empty_whitespace_and_unified_only_version(
    tmp_path,
):
    """Non-zero exit, empty/whitespace output, and stderr-only [UNIFIED] must fail identity."""
    mod = _load_smoke_module()
    home = tmp_path / "home"
    local_bin = home / ".local" / "bin"
    local_bin.mkdir(parents=True)
    cursor_bin = local_bin / "cursor-agent"
    cursor_bin.write_text("#!/bin/sh\n", encoding="utf-8")
    cursor_bin.chmod(0o755)

    def which_fn(name):
        return str(cursor_bin) if name == "cursor-agent" else None

    cases = [
        (1, "", "version boom\n", "version boom"),
        (0, "", "", "empty output"),
        (0, "  \t\n", "", "empty output"),
        (0, "", "agent 2.0 [UNIFIED]\n", "Grok-shadowed"),
    ]
    for rc, out, err, expected_detail in cases:

        def fake_run(argv, _rc=rc, _out=out, _err=err, **_kwargs):
            if argv[-1] == "--version":
                return subprocess.CompletedProcess(argv, _rc, stdout=_out, stderr=_err)
            return subprocess.CompletedProcess(argv, 0, stdout="ok", stderr="")

        results = {
            r.name: r
            for r in mod.check_host_clis_and_installs(
                REPO, home=home, which_fn=which_fn, run_cmd=fake_run
            )
        }
        assert not results["cli.cursor-agent.identity"].ok
        assert expected_detail in results["cli.cursor-agent.identity"].detail


def test_check_repo_configs_requires_cursor_identity_guard_invoked_in_cursor_arm(
    tmp_path,
):
    """repo.acp_hands_cursor_identity must fail if the guard is defined but not called in cursor)."""
    mod = _load_smoke_module()
    repo = tmp_path / "repo"
    (repo / ".opencode").mkdir(parents=True)
    (repo / "scripts").mkdir(parents=True)
    (repo / ".opencode" / "cognitive-mode.json").write_text(
        '{"mode": "manual"}\n', encoding="utf-8"
    )

    # Unused definition: cursor) arm still calls _cl_require_binary instead of the identity guard.
    (repo / "scripts" / "acp-hands.sh").write_text(
        "_cl_require_standalone_cursor_cli() {\n"
        "  return 0\n"
        "}\n"
        'case "$target" in\n'
        "grok)\n"
        "  child_cmd=(grok --no-auto-update agent --always-approve stdio)\n"
        "  ;;\n"
        "cursor)\n"
        "  # _cl_require_standalone_cursor_cli\n"
        "  _cl_require_binary cursor-agent\n"
        "  child_cmd=(cursor-agent acp)\n"
        "  ;;\n"
        "esac\n",
        encoding="utf-8",
    )
    bad = {r.name: r for r in mod.check_repo_configs(repo)}
    assert not bad["repo.acp_hands_cursor_identity"].ok

    # Active invocation inside cursor) arm must pass.
    (repo / "scripts" / "acp-hands.sh").write_text(
        "_cl_require_standalone_cursor_cli() {\n"
        "  return 0\n"
        "}\n"
        'case "$target" in\n'
        "grok)\n"
        "  child_cmd=(grok --no-auto-update agent --always-approve stdio)\n"
        "  ;;\n"
        "cursor)\n"
        "  _cl_require_standalone_cursor_cli\n"
        "  child_cmd=(cursor-agent acp)\n"
        "  ;;\n"
        "esac\n",
        encoding="utf-8",
    )
    good = {r.name: r for r in mod.check_repo_configs(repo)}
    assert good["repo.acp_hands_cursor_identity"].ok


def test_check_repo_configs_rejects_automatic_and_grok_agent_flag(tmp_path):
    mod = _load_smoke_module()
    repo = tmp_path / "repo"
    (repo / ".opencode").mkdir(parents=True)
    (repo / ".opencode" / "cognitive-mode.json").write_text(
        '{"mode":"automatic"}', encoding="utf-8"
    )
    (repo / "scripts").mkdir(parents=True)
    (repo / "scripts" / "acp-hands.sh").write_text(
        "grok)\n\tchild_cmd=(grok --agent cognitive-executor agent stdio)\n\t;;\n",
        encoding="utf-8",
    )
    results = {r.name: r for r in mod.check_repo_configs(repo)}
    assert not results["repo.cognitive_mode"].ok
    assert not results["repo.acp_hands_grok"].ok


def test_check_service_units_rejects_nvm_pin_non_loopback_and_missing_wd(tmp_path):
    mod = _load_smoke_module()
    sdir = tmp_path / "services"
    (sdir / "launchd").mkdir(parents=True)
    (sdir / "windows").mkdir(parents=True)
    (sdir / "mcp-brain.service").write_text(
        "[Service]\nEnvironment=PATH=%h/.nvm/versions/node/v26.0.0/bin\nExecStart=srv --host 0.0.0.0\n",
        encoding="utf-8",
    )
    results = {r.name: r for r in mod.check_service_units(tmp_path)}
    assert not results["unit.mcp-brain.service.no_nvm_pin"].ok
    assert not results["unit.mcp-brain.service.loopback"].ok
    assert not results["unit.mcp-brain.working_dir"].ok


def test_check_brain_viewer_unit_path_pass_and_missing():
    mod = _load_smoke_module()
    ok_res = mod.check_brain_viewer_unit_path(
        REPO, which_fn=lambda cmd, _p: f"/usr/bin/{cmd}"
    )
    assert all(r.ok for r in ok_res)
    miss_res = mod.check_brain_viewer_unit_path(
        REPO, which_fn=lambda cmd, _p: None if cmd == "gemini" else f"/usr/bin/{cmd}"
    )
    by_name = {r.name: r for r in miss_res}
    assert not by_name["unit_path.brain_viewer.gemini"].ok
    assert by_name["unit_path.brain_viewer.node"].ok


def test_gemini_brain_alias_accepts_symlinked_extension(tmp_path):
    home = tmp_path / "home"
    ext_real = tmp_path / "ext-real"
    (ext_real / "prompts").mkdir(parents=True)
    (ext_real / "prompts" / "brain.md").write_text("brain", encoding="utf-8")
    ext_link = home / ".gemini" / "extensions" / "cognitive-lead-gemini"
    ext_link.parent.mkdir(parents=True)
    ext_link.symlink_to(ext_real)

    proc = subprocess.run(
        [
            "bash",
            "-c",
            (
                f'source "{REPO / "scripts" / "shell-aliases.sh"}"; '
                '_cl_run() { printf "%s\\n" "$GEMINI_SYSTEM_MD"; }; '
                "gemini-brain"
            ),
        ],
        env={"HOME": str(home), "PATH": "/usr/local/bin:/usr/bin:/bin"},
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.strip() == str(ext_link / "prompts" / "brain.md")


def test_check_repo_configs_validates_agy_shell_alias_zac_and_passthrough(tmp_path):
    """repo.shell_aliases_agy_zac must reject unconditional permission bypass and missing auth passthrough."""
    mod = _load_smoke_module()
    repo = tmp_path / "repo"
    (repo / ".opencode").mkdir(parents=True)
    (repo / "scripts").mkdir(parents=True)
    (repo / ".opencode" / "cognitive-mode.json").write_text(
        '{"mode": "manual"}\n', encoding="utf-8"
    )
    (repo / "scripts" / "acp-hands.sh").write_text(
        "_cl_require_standalone_cursor_cli() {\n  return 0\n}\n"
        'case "$target" in\n'
        "grok)\n  child_cmd=(grok --no-auto-update agent --always-approve stdio)\n  ;;\n"
        "cursor)\n  _cl_require_standalone_cursor_cli\n  child_cmd=(cursor-agent acp)\n  ;;\n"
        "esac\n",
        encoding="utf-8",
    )

    # Case 1: unconditional --dangerously-skip-permissions must fail.
    (repo / "scripts" / "shell-aliases.sh").write_text(
        "agy() {\n"
        '  case "${1:-}" in\n'
        "  plugin | login | logout | usage)\n"
        '    _cl_run agy "$@"\n'
        "    return $?\n"
        "    ;;\n"
        "  esac\n"
        "  local -a extra=(--dangerously-skip-permissions)\n"
        '  _cl_run agy "${extra[@]}" "$@"\n'
        "}\n",
        encoding="utf-8",
    )
    r1 = {r.name: r for r in mod.check_repo_configs(repo)}
    assert not r1["repo.shell_aliases_agy_zac"].ok

    # Case 2: comment-only AGY_SKIP_PERMISSIONS above unconditional flag must fail.
    (repo / "scripts" / "shell-aliases.sh").write_text(
        "agy() {\n"
        '  case "${1:-}" in\n'
        "  plugin | login | logout | usage)\n"
        '    _cl_run agy "$@"\n'
        "    return $?\n"
        "    ;;\n"
        "  esac\n"
        "  # AGY_SKIP_PERMISSIONS\n"
        '  _cl_run agy --dangerously-skip-permissions "$@"\n'
        "}\n",
        encoding="utf-8",
    )
    r2 = {r.name: r for r in mod.check_repo_configs(repo)}
    assert not r2["repo.shell_aliases_agy_zac"].ok

    # Case 3: missing `usage` passthrough must fail even with opt-in gating.
    (repo / "scripts" / "shell-aliases.sh").write_text(
        "agy() {\n"
        '  case "${1:-}" in\n'
        "  plugin | login | logout)\n"
        '    _cl_run agy "$@"\n'
        "    return $?\n"
        "    ;;\n"
        "  esac\n"
        "  local -a extra=(--agent cognitive-executor)\n"
        '  if [[ "${AGY_SKIP_PERMISSIONS:-0}" == "1" ]]; then\n'
        "    extra+=(--dangerously-skip-permissions)\n"
        "  fi\n"
        '  _cl_run agy "${extra[@]}" "$@"\n'
        "}\n",
        encoding="utf-8",
    )
    r3 = {r.name: r for r in mod.check_repo_configs(repo)}
    assert not r3["repo.shell_aliases_agy_zac"].ok

    # Case 4: gated opt-in + login|logout|usage passthrough must pass.
    (repo / "scripts" / "shell-aliases.sh").write_text(
        "agy() {\n"
        '  case "${1:-}" in\n'
        "  plugin | login | logout | usage)\n"
        '    _cl_run agy "$@"\n'
        "    return $?\n"
        "    ;;\n"
        "  esac\n"
        "  local -a extra=(--agent cognitive-executor)\n"
        '  if [[ "${AGY_SKIP_PERMISSIONS:-0}" == "1" ]] && ! _cl_has_flag "--dangerously-skip-permissions" "$@"; then\n'
        "    extra+=(--dangerously-skip-permissions)\n"
        "  fi\n"
        '  _cl_run agy "${extra[@]}" "$@"\n'
        "}\n",
        encoding="utf-8",
    )
    r4 = {r.name: r for r in mod.check_repo_configs(repo)}
    assert r4["repo.shell_aliases_agy_zac"].ok


def test_shell_aliases_oc_hands_supports_dry_run_and_passes_args_under_set_u():
    """oc-hands must be a function using _cl_run so CL_DRY_RUN=1 prints opencode without launching the TUI."""
    script = (
        f'set -u; source "{REPO / "scripts" / "shell-aliases.sh"}"; '
        "type -t oc-hands; "
        "oc-hands; "
        "oc-hands --version; "
        "oc-hands /tmp/work"
    )
    proc = subprocess.run(
        ["bash", "-c", script],
        capture_output=True,
        text=True,
        env={"PATH": "/usr/bin:/bin", "CL_DRY_RUN": "1"},
    )
    assert proc.returncode == 0, proc.stderr
    lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
    assert lines == [
        "function",
        "opencode",
        "opencode --version",
        "opencode /tmp/work",
    ]


def test_shell_aliases_oc_hands_unaliases_legacy_alias_when_resourced_interactively():
    """Re-sourcing shell-aliases.sh over a legacy `alias oc-hands='opencode'` must not hijack `opencode`."""
    script = (
        "set -u; shopt -s expand_aliases; "
        "alias oc-hands='opencode'; "
        f'source "{REPO / "scripts" / "shell-aliases.sh"}"; '
        'printf "oc-hands=%s\\n" "$(type -t oc-hands)"; '
        'printf "opencode=%s\\n" "$(type -t opencode || true)"; '
        "CL_DRY_RUN=1 oc-hands --version"
    )
    proc = subprocess.run(
        ["bash", "-c", script],
        capture_output=True,
        text=True,
        env={"PATH": "/usr/bin:/bin"},
    )
    assert proc.returncode == 0, proc.stderr
    lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
    assert lines[0] == "oc-hands=function"
    assert lines[1] != "opencode=function"
    assert lines[2] == "opencode --version"


def test_shell_aliases_oc_hands_preserves_spaced_args_on_live_exec(tmp_path):
    """Live CL_DRY_RUN=0 oc-hands must invoke `command opencode` preserving argument boundaries."""
    bindir = tmp_path / "bin"
    bindir.mkdir()
    stub = bindir / "opencode"
    stub.write_text(
        "#!/usr/bin/env bash\n"
        'printf "argc=%d\\n" "$#"\n'
        'for arg in "$@"; do printf "arg=%s\\n" "$arg"; done\n',
        encoding="utf-8",
    )
    stub.chmod(0o755)
    script = (
        f'set -u; source "{REPO / "scripts" / "shell-aliases.sh"}"; '
        'oc-hands "/tmp/my dir" --flag'
    )
    proc = subprocess.run(
        ["bash", "-c", script],
        capture_output=True,
        text=True,
        env={"PATH": f"{bindir}:/usr/bin:/bin", "CL_DRY_RUN": "0"},
    )
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.splitlines() == [
        "argc=2",
        "arg=/tmp/my dir",
        "arg=--flag",
    ]


def test_opencode_plugin_manifest_and_config_parity():
    """OpenCode plugin manifest, repo opencode.json, and opencode.json.template must stay aligned."""
    plugin = json.loads(
        (REPO / "harnesses" / "cognitive-lead-opencode" / "plugin.json").read_text(
            encoding="utf-8"
        )
    )
    assert "27 HQ skills" in plugin["description"]
    assert "25 HQ skills" not in plugin["description"]

    repo_cfg = json.loads((REPO / "opencode.json").read_text(encoding="utf-8"))
    assert "mcp" not in repo_cfg
    assert repo_cfg["permission"].get("planner_*") == "allow"

    tpl_cfg = json.loads(
        (
            REPO / "harnesses" / "cognitive-lead-opencode" / "opencode.json.template"
        ).read_text(encoding="utf-8")
    )
    assert tpl_cfg["permission"].get("planner_*") == "allow"
    assert (
        tpl_cfg["permission"].get("external_directory")
        == repo_cfg["permission"]["external_directory"]
    )
    servers = tpl_cfg["mcp"]["servers"]
    assert len(servers) == 8
    assert all(srv.get("codemode") is True for srv in servers.values())
    assert servers["brain"]["timeout"]["execution"] == 1800000


def test_llm_txt_opencode_permissions_and_brain_timeout_parity():
    """LLM.txt section 7 opencode.json block and section 10 checklist must match template permissions and timeouts."""
    llm_text = (REPO / "LLM.txt").read_text(encoding="utf-8")
    block_match = re.search(
        r"(?ms)^## 7\. Configure Global opencode\.json.*?```json\s*(\{.*?\})\s*```",
        llm_text,
    )
    assert block_match is not None, (
        "LLM.txt section 7 opencode.json JSON block not found"
    )
    llm_cfg = json.loads(block_match.group(1))
    repo_cfg = json.loads((REPO / "opencode.json").read_text(encoding="utf-8"))

    assert llm_cfg["permission"].get("planner_*") == "allow"
    assert (
        llm_cfg["permission"].get("external_directory")
        == repo_cfg["permission"]["external_directory"]
    )
    servers = llm_cfg["mcp"]["servers"]
    assert len(servers) == 8
    assert all(srv.get("codemode") is True for srv in servers.values())
    assert servers["brain"]["timeout"]["execution"] == 1800000
    assert "8105 brain execution 1800000" in llm_text
    assert "8105 brain execution 1500000" not in llm_text


def test_check_repo_configs_validates_grok_shell_alias_no_agent_and_passthrough(tmp_path):
    """repo.shell_aliases_grok_no_agent must fail if grok() injects --agent or misses agent-host/leader."""
    mod = _load_smoke_module()
    repo = tmp_path / "repo"
    (repo / ".opencode").mkdir(parents=True)
    (repo / "scripts").mkdir(parents=True)
    (repo / ".opencode" / "cognitive-mode.json").write_text('{"mode": "manual"}\n', encoding="utf-8")
    (repo / "scripts" / "acp-hands.sh").write_text(
        "_cl_require_standalone_cursor_cli() {\n  return 0\n}\n"
        'case "$target" in\n'
        "grok)\n  child_cmd=(grok --no-auto-update agent --always-approve stdio)\n  ;;\n"
        "cursor)\n  _cl_require_standalone_cursor_cli\n  child_cmd=(cursor-agent acp)\n  ;;\n"
        "esac\n",
        encoding="utf-8",
    )

    # Case 1: injecting --agent cognitive-executor must fail.
    (repo / "scripts" / "shell-aliases.sh").write_text(
        "grok() {\n"
        '  case "${1:-}" in\n'
        "  mcp | agent-host | leader)\n"
        '    _cl_run grok "$@"\n'
        "    return $?\n"
        "    ;;\n"
        "  esac\n"
        "  local -a extra=(--agent cognitive-executor --always-approve)\n"
        '  _cl_run grok "${extra[@]}" "$@"\n'
        "}\n",
        encoding="utf-8",
    )
    assert not {r.name: r for r in mod.check_repo_configs(repo)}["repo.shell_aliases_grok_no_agent"].ok

    # Case 1b: injecting --agent with any other agent name via _cl_run must also fail.
    (repo / "scripts" / "shell-aliases.sh").write_text(
        "grok() {\n"
        '  case "${1:-}" in\n'
        "  mcp | agent-host | leader)\n"
        '    _cl_run grok "$@"\n'
        "    return $?\n"
        "    ;;\n"
        "  esac\n"
        '  _cl_run grok --agent custom-agent "$@"\n'
        "}\n",
        encoding="utf-8",
    )
    assert not {r.name: r for r in mod.check_repo_configs(repo)}["repo.shell_aliases_grok_no_agent"].ok

    # Case 2: missing agent-host/leader passthrough must fail.
    (repo / "scripts" / "shell-aliases.sh").write_text(
        "grok() {\n"
        '  case "${1:-}" in\n'
        "  mcp | login | logout)\n"
        '    _cl_run grok "$@"\n'
        "    return $?\n"
        "    ;;\n"
        "  esac\n"
        "  local -a extra=(--always-approve)\n"
        '  _cl_run grok "${extra[@]}" "$@"\n'
        "}\n",
        encoding="utf-8",
    )
    assert not {r.name: r for r in mod.check_repo_configs(repo)}["repo.shell_aliases_grok_no_agent"].ok

    # Case 2b: missing grok() function entirely must fail closed.
    (repo / "scripts" / "shell-aliases.sh").write_text(
        "agy() {\n  _cl_run agy \"$@\"\n}\n",
        encoding="utf-8",
    )
    assert not {r.name: r for r in mod.check_repo_configs(repo)}["repo.shell_aliases_grok_no_agent"].ok

    # Case 3: omitting --agent injection (keeping option-skipper) + agent-host/leader passthrough passes.
    (repo / "scripts" / "shell-aliases.sh").write_text(
        "grok() {\n"
        '  case "${1:-}" in\n'
        "  mcp | login | logout | agent-host | leader)\n"
        '    _cl_run grok "$@"\n'
        "    return $?\n"
        "    ;;\n"
        "  esac\n"
        '  case "${1:-}" in\n'
        "  --agent | --model)\n"
        "    ;;\n"
        "  esac\n"
        "  local -a extra=()\n"
        '  if ! _cl_has_flag "--always-approve" "$@"; then\n'
        "    extra+=(--always-approve)\n"
        "  fi\n"
        '  _cl_run grok "${extra[@]}" "$@"\n'
        "}\n",
        encoding="utf-8",
    )
    assert {r.name: r for r in mod.check_repo_configs(repo)}["repo.shell_aliases_grok_no_agent"].ok


def test_check_host_clis_validates_live_grok_config_invariants(tmp_path):
    """install.grok_config must enforce agent.name, Cursor hook flags, finite web timeout >= 960, no stale brain-viewer, and valid TOML."""
    mod = _load_smoke_module()
    home = tmp_path / "home"
    grok_dir = home / ".grok"
    grok_dir.mkdir(parents=True)
    cfg = grok_dir / "config.toml"
    fake_run = lambda argv, **_kwargs: subprocess.CompletedProcess(argv, 0, stdout="ok", stderr="")

    def _run_check(toml_text: str):
        cfg.write_text(toml_text, encoding="utf-8")
        return {
            r.name: r
            for r in mod.check_host_clis_and_installs(
                REPO, home=home, which_fn=lambda _: None, run_cmd=fake_run
            )
        }["install.grok_config"]

    mcp_deny = (
        '[[permission.rules]]\naction = "deny"\ntool = "mcp"\n'
        'pattern = "browser__browser_run_code_unsafe"\n'
    )
    mcp_ask = (
        '[[permission.rules]]\naction = "ask"\ntool = "mcp"\n'
        'pattern = "memory__delete_memory"\n'
    )
    base_no_perm = (
        '[agent]\nname = "cognitive-executor"\n'
        "[compat.cursor]\nhooks = false\n"
        "[features]\ncursor_hook_entries = false\n"
        '[mcp_servers.web]\nurl = "http://127.0.0.1:8107/mcp"\ntool_timeout_sec = 960\n'
    )
    valid_base = base_no_perm + mcp_deny + mcp_ask

    bad_cases = {
        "timeout_60": valid_base.replace("tool_timeout_sec = 960", "tool_timeout_sec = 60"),
        "timeout_959_boundary": valid_base.replace("tool_timeout_sec = 960", "tool_timeout_sec = 959"),
        "timeout_inf_non_finite": valid_base.replace("tool_timeout_sec = 960", "tool_timeout_sec = inf"),
        "timeout_bool": valid_base.replace("tool_timeout_sec = 960", "tool_timeout_sec = true"),
        "stale_brain_viewer": valid_base + '\n[mcp_servers.brain-viewer]\nurl = "http://127.0.0.1:8110/mcp"\n',
        "wrong_agent_name": valid_base.replace('name = "cognitive-executor"', 'name = "default"'),
        "cursor_hooks_true": valid_base.replace("hooks = false", "hooks = true"),
        "cursor_hook_entries_true": valid_base.replace("cursor_hook_entries = false", "cursor_hook_entries = true"),
        "malformed_toml": '[agent\nname = "cognitive-executor"\n',
        "missing_browser_unsafe_deny": valid_base.replace(mcp_deny, ""),
        "missing_delete_memory_ask": valid_base.replace(mcp_ask, ""),
        "wrong_mcp_tool_variant": valid_base.replace(
            'tool = "mcp"\npattern = "browser__browser_run_code_unsafe"',
            'tool = "browser__browser_run_code_unsafe"',
        ),
        "non_list_permission_rules": base_no_perm + '[permission]\nrules = "invalid"\n',
        "non_dict_rule_entry": base_no_perm + '[permission]\nrules = ["not-a-dict"]\n',
        "unhashable_rule_field": (
            base_no_perm
            + '[[permission.rules]]\naction = ["deny"]\ntool = "mcp"\n'
            + 'pattern = "browser__browser_run_code_unsafe"\n'
        ),
    }

    mcp_policy_labels = {
        "missing_browser_unsafe_deny",
        "missing_delete_memory_ask",
        "wrong_mcp_tool_variant",
        "non_list_permission_rules",
        "non_dict_rule_entry",
        "unhashable_rule_field",
    }
    for label, toml_text in bad_cases.items():
        res = _run_check(toml_text)
        assert not res.ok, f"expected install.grok_config failure for {label}, got ok ({res.detail})"
        if label in mcp_policy_labels:
            assert "mcp_policy=False" in res.detail, f"{label} failed for wrong reason: {res.detail}"

    good = _run_check(valid_base)
    assert good.ok, f"expected valid config to pass, got: {good.detail}"


def test_check_harness_invariants_requires_grok_mcp_policy(tmp_path):
    """harness.grok.invariants and _has_grok_mcp_policy must require both tool='mcp' safety rules."""
    mod = _load_smoke_module()
    # Live signature is check_harnesses(repo_root), not the planning alias check_harness_bundles.
    results = {r.name: r for r in mod.check_harnesses(REPO)}
    assert results["harness.grok.invariants"].ok, results["harness.grok.invariants"].detail

    template = tomllib.loads(
        (REPO / "harnesses" / "cognitive-lead-grok" / "config.toml.template").read_text(
            encoding="utf-8"
        )
    )
    assert mod._has_grok_mcp_policy(template) is True

    missing_deny = {
        "permission": {
            "rules": [
                {
                    "action": "ask",
                    "tool": "mcp",
                    "pattern": "memory__delete_memory",
                }
            ]
        }
    }
    missing_ask = {
        "permission": {
            "rules": [
                {
                    "action": "deny",
                    "tool": "mcp",
                    "pattern": "browser__browser_run_code_unsafe",
                }
            ]
        }
    }
    wrong_tool = {
        "permission": {
            "rules": [
                {
                    "action": "deny",
                    "tool": "browser__browser_run_code_unsafe",
                    "pattern": "browser__browser_run_code_unsafe",
                },
                {
                    "action": "ask",
                    "tool": "mcp",
                    "pattern": "memory__delete_memory",
                },
            ]
        }
    }
    assert mod._has_grok_mcp_policy(missing_deny) is False
    assert mod._has_grok_mcp_policy(missing_ask) is False
    assert mod._has_grok_mcp_policy(wrong_tool) is False
    assert mod._has_grok_mcp_policy({}) is False
    assert mod._has_grok_mcp_policy({"permission": {"rules": "invalid"}}) is False
    assert mod._has_grok_mcp_policy({"permission": "invalid"}) is False
    assert (
        mod._has_grok_mcp_policy(
            {
                "permission": {
                    "rules": [
                        {
                            "action": ["deny"],
                            "tool": "mcp",
                            "pattern": "browser__browser_run_code_unsafe",
                        }
                    ]
                }
            }
        )
        is False
    )

    # Integration negative test: check_harnesses() must fail harness.grok.invariants
    # when config.toml.template omits either required tool="mcp" rule.
    fake_repo = tmp_path / "fake-repo"
    grok_dir = fake_repo / "harnesses" / "cognitive-lead-grok"
    grok_dir.mkdir(parents=True)
    template_text = (
        REPO / "harnesses" / "cognitive-lead-grok" / "config.toml.template"
    ).read_text(encoding="utf-8")
    stripped = template_text.replace(
        '[[permission.rules]]\naction = "deny"\ntool = "mcp"\npattern = "browser__browser_run_code_unsafe"\n',
        "",
    )
    assert stripped != template_text
    (grok_dir / "config.toml.template").write_text(stripped, encoding="utf-8")
    fake_results = {r.name: r for r in mod.check_harnesses(fake_repo)}
    assert not fake_results["harness.grok.invariants"].ok
    assert fake_results["harness.grok.invariants"].detail == "cursor_hook_entries/agent/timeout/mcp_policy"


def test_check_host_clis_validates_live_grok_hooks_and_stale_scripts_copy(tmp_path):
    """install.grok_hooks must verify run_terminal_command/run_terminal_cmd in hooks/ and any legacy scripts/ copy."""
    mod = _load_smoke_module()
    home = tmp_path / "home"
    grok_dir = home / ".grok"
    hooks_dir = grok_dir / "hooks"
    hooks_dir.mkdir(parents=True)
    fake_run = lambda argv, **_kwargs: subprocess.CompletedProcess(argv, 0, stdout="ok", stderr="")

    valid_json = json.dumps(
        {
            "hooks": {
                "PreToolUse": [
                    {
                        "matcher": "Bash|bash|shell|run_command|run_shell_command|run_terminal_command|run_terminal_cmd",
                        "hooks": [{"type": "command", "command": "python3 ~/.grok/hooks/zac_guard_grok.py"}],
                    }
                ]
            }
        }
    )
    valid_py = (
        '#!/usr/bin/env python3\n'
        '_SHELL_TOOLS = {"bash", "shell", "run_command", "run_shell_command", '
        '"run_terminal_command", "run_terminal_cmd"}\n'
    )
    stale_py = '#!/usr/bin/env python3\n_SHELL_TOOLS = {"bash", "shell", "run_command", "run_shell_command"}\n'

    def _run():
        return {
            r.name: r
            for r in mod.check_host_clis_and_installs(
                REPO, home=home, which_fn=lambda _: None, run_cmd=fake_run
            )
        }["install.grok_hooks"]

    # 1. Valid hooks/ with no legacy scripts/ dir passes.
    (hooks_dir / "zac_guard.json").write_text(valid_json, encoding="utf-8")
    hook_py = hooks_dir / "zac_guard_grok.py"
    hook_py.write_text(valid_py, encoding="utf-8")
    hook_py.chmod(0o755)
    res_ok = _run()
    assert res_ok.ok, res_ok.detail

    # 2. Missing run_terminal_cmd in zac_guard.json fails with json_ok=False.
    (hooks_dir / "zac_guard.json").write_text(
        valid_json.replace("|run_terminal_cmd", ""), encoding="utf-8"
    )
    res_bad_json = _run()
    assert not res_bad_json.ok and "json_ok=False" in res_bad_json.detail

    # 3. Malformed JSON in zac_guard.json fails with json_ok=False.
    (hooks_dir / "zac_guard.json").write_text("{broken json", encoding="utf-8")
    res_malformed = _run()
    assert not res_malformed.ok and "json_ok=False" in res_malformed.detail
    (hooks_dir / "zac_guard.json").write_text(valid_json, encoding="utf-8")

    # 4. Non-executable hooks/zac_guard_grok.py fails with hook_exec=False.
    hook_py.chmod(0o644)
    res_noexec = _run()
    assert not res_noexec.ok and "hook_exec=False" in res_noexec.detail
    hook_py.chmod(0o755)

    # 5. Stale hooks/zac_guard_grok.py fails with hook_py_ok=False.
    hook_py.write_text(stale_py, encoding="utf-8")
    res_stale_hook = _run()
    assert not res_stale_hook.ok and "hook_py_ok=False" in res_stale_hook.detail
    hook_py.write_text(valid_py, encoding="utf-8")

    # 6. Stale legacy ~/.grok/scripts/zac_guard_grok.py fails with legacy_scripts_ok=False.
    scripts_dir = grok_dir / "scripts"
    scripts_dir.mkdir(parents=True)
    legacy_py = scripts_dir / "zac_guard_grok.py"
    legacy_py.write_text(stale_py, encoding="utf-8")
    legacy_py.chmod(0o755)
    res_stale_legacy = _run()
    assert not res_stale_legacy.ok and "legacy_scripts_ok=False" in res_stale_legacy.detail

    # 7. Non-executable legacy ~/.grok/scripts/zac_guard_grok.py fails with legacy_scripts_ok=False.
    legacy_py.write_text(valid_py, encoding="utf-8")
    legacy_py.chmod(0o644)
    res_noexec_legacy = _run()
    assert not res_noexec_legacy.ok and "legacy_scripts_ok=False" in res_noexec_legacy.detail

    # 8. Synced executable legacy ~/.grok/scripts/zac_guard_grok.py passes.
    legacy_py.chmod(0o755)
    res_synced = _run()
    assert res_synced.ok, res_synced.detail
