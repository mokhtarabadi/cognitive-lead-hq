"""Regression tests for Grok TUI, Gemini CLI adapters, and bash launcher aliases."""

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GROK_GUARD = (
    ROOT / "harnesses" / "cognitive-lead-grok" / "scripts" / "zac_guard_grok.py"
)
GEMINI_GUARD = (
    ROOT / "harnesses" / "cognitive-lead-gemini" / "scripts" / "zac_guard_gemini.py"
)
ALIASES = ROOT / "scripts" / "shell-aliases.sh"


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_grok_guard_denies_git_writes_and_allows_mv():
    mod = _load(GROK_GUARD, "zac_guard_grok")
    for cmd in (
        "git add .",
        "/usr/bin/git commit -m x",
        "git --git-dir=/tmp/.git push",
        "git -c a=b checkout main",
    ):
        res = mod.decide({"tool_name": "Bash", "tool_input": {"command": cmd}})
        assert res["decision"] == "deny"
        assert res["hookSpecificOutput"]["permissionDecision"] == "deny"
    assert (
        mod.decide({"tool_name": "Bash", "tool_input": {"command": "git mv a b"}})[
            "decision"
        ]
        == "allow"
    )
    assert (
        mod.decide({"tool_name": "Bash", "tool_input": {"command": "git status"}})[
            "decision"
        ]
        == "allow"
    )
    assert (
        mod.decide({"tool_name": "Read", "tool_input": {"path": "AGENTS.md"}})[
            "decision"
        ]
        == "allow"
    )
    assert mod.decide(["bad"])["decision"] == "ask"
    assert (
        mod.decide({"tool_name": "Bash", "tool_input": {"command": ["git", "add"]}})[
            "decision"
        ]
        == "ask"
    )


def test_grok_guard_cli_exit_2_on_deny():
    proc = subprocess.run(
        [sys.executable, str(GROK_GUARD)],
        input=json.dumps({"tool_name": "bash", "tool_input": {"command": "git add ."}}),
        text=True,
        capture_output=True,
    )
    assert proc.returncode == 2
    assert json.loads(proc.stdout)["decision"] == "deny"


def test_gemini_guard_denies_git_writes_and_allows_mv():
    mod = _load(GEMINI_GUARD, "zac_guard_gemini")
    for cmd in (
        "git add .",
        "/usr/bin/git commit -m x",
        "git --git-dir=/tmp/.git push",
        "git checkout main",
    ):
        res = mod.decide(
            {"tool_name": "run_shell_command", "tool_input": {"command": cmd}}
        )
        assert res["decision"] == "deny"
        assert "reason" in res
    assert (
        mod.decide(
            {"tool_name": "run_shell_command", "tool_input": {"command": "git mv a b"}}
        )["decision"]
        == "allow"
    )
    assert (
        mod.decide(
            {"tool_name": "run_shell_command", "tool_input": {"command": "git status"}}
        )["decision"]
        == "allow"
    )
    assert (
        mod.decide({"tool_name": "read_file", "tool_input": {"path": "AGENTS.md"}})[
            "decision"
        ]
        == "allow"
    )
    assert mod.decide(["bad"])["decision"] == "deny"
    assert (
        mod.decide({"tool_name": "run_shell_command", "tool_input": {"command": 123}})[
            "decision"
        ]
        == "deny"
    )


def test_gemini_guard_cli_outputs_valid_json_exit_0_per_spec():
    proc = subprocess.run(
        [sys.executable, str(GEMINI_GUARD)],
        input=json.dumps(
            {
                "tool_name": "run_shell_command",
                "tool_input": {"command": "git commit -m x"},
            }
        ),
        text=True,
        capture_output=True,
    )
    assert proc.returncode == 0
    assert json.loads(proc.stdout)["decision"] == "deny"


def test_builder_emits_grok_and_gemini_targets():
    scripts_dir = str(ROOT / "scripts")
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    import build_antigravity_plugin as builder

    grok_files = builder.expected_grok_files()
    gemini_files = builder.expected_gemini_files()
    grok_root = ROOT / "harnesses" / "cognitive-lead-grok"
    gemini_root = ROOT / "harnesses" / "cognitive-lead-gemini"
    assert (grok_root / "agents" / "cognitive-discovery.md") in grok_files
    executor_agent = grok_root / "agents" / "cognitive-executor.md"
    assert executor_agent in grok_files
    executor_head = grok_files[executor_agent].decode("utf-8").split("---", 2)[1]
    assert "name: cognitive-executor" in executor_head
    assert "readonly: true" not in executor_head
    assert (grok_root / "skills" / "cognitive-executor" / "SKILL.md") in grok_files
    assert (grok_root / "skills" / "react-vite" / "SKILL.md") in grok_files
    assert (gemini_root / "agents" / "cognitive-discovery.md") in gemini_files
    assert (gemini_root / "skills" / "cognitive-executor" / "SKILL.md") in gemini_files
    assert (gemini_root / "skills" / "react-vite" / "SKILL.md") in gemini_files


def test_shell_aliases_syntax_and_subcommand_passthrough():
    assert ALIASES.is_file()
    syntax = subprocess.run(
        ["bash", "-n", str(ALIASES)], text=True, capture_output=True
    )
    assert syntax.returncode == 0, syntax.stderr
    # Verify wrapper injects flags on bare/prompt invocations and passes subcommands untouched
    probe = subprocess.run(
        [
            "bash",
            "-c",
            (
                f"source {ALIASES!s}; "
                "CL_DRY_RUN=1 agy --version; "
                "CL_DRY_RUN=1 agy 'hello'; "
                "CL_DRY_RUN=1 agy --agent custom 'hi'; "
                "CL_DRY_RUN=1 agent mcp list; "
                "CL_DRY_RUN=1 agent 'hello'; "
                "CL_DRY_RUN=1 grok update; "
                "CL_DRY_RUN=1 grok 'hello'; "
                "CL_DRY_RUN=1 gemini extensions list; "
                "CL_DRY_RUN=1 gemini 'hello'; "
                "CL_DRY_RUN=1 gemini --approval-mode=plan 'hi'; "
                "CL_DRY_RUN=1 agy acp; "
                "CL_DRY_RUN=1 grok agent stdio; "
                "CL_DRY_RUN=1 grok agent --agent custom stdio; "
                "CL_DRY_RUN=1 grok --no-auto-update agent stdio; "
                "CL_DRY_RUN=1 agy acp --agent custom"
            ),
        ],
        text=True,
        capture_output=True,
    )
    assert probe.returncode == 0, probe.stderr
    lines = probe.stdout.strip().splitlines()
    assert lines[0] == "agy --version"
    assert (
        "--agent cognitive-executor" in lines[1]
        and "--dangerously-skip-permissions" not in lines[1]
    )
    assert "--agent custom" in lines[2] and "--agent cognitive-executor" not in lines[2]
    assert lines[3] == "agent mcp list"
    assert (
        "--force" in lines[4] and "--approve-mcps" in lines[4] and "--trust" in lines[4]
    )
    assert lines[5] == "grok update"
    assert "--always-approve" in lines[6] and "--agent" not in lines[6]
    assert lines[7] == "gemini extensions list"
    assert "--approval-mode=yolo" in lines[8] and "--skip-trust" in lines[8]
    assert "--approval-mode=plan" in lines[9] and "--approval-mode=yolo" not in lines[9]
    assert lines[10] == "agy acp --agent cognitive-executor"
    assert lines[11] == "grok agent stdio"
    assert lines[12] == "grok agent --agent custom stdio"
    assert lines[13] == "grok --no-auto-update agent stdio"
    assert lines[14] == "agy acp --agent custom"


def test_gemini_extension_manifest_omits_unsupported_trust_key():
    manifest = json.loads(
        (
            ROOT / "harnesses" / "cognitive-lead-gemini" / "gemini-extension.json"
        ).read_text(encoding="utf-8")
    )
    assert manifest["mcpServers"], "expected configured MCP servers"
    for name, cfg in manifest["mcpServers"].items():
        assert "trust" not in cfg, (
            f"gemini-extension.json mcpServers.{name} must not set unsupported 'trust'"
        )


def test_unified_cli_rules_do_not_duplicate_the_hands_table():
    grok_doc = (ROOT / "docs" / "grok.md").read_text(encoding="utf-8")
    cursor_doc = (ROOT / "docs" / "cursor.md").read_text(encoding="utf-8")
    grok_hands = (
        ROOT / "harnesses" / "cognitive-lead-grok" / "rules" / "grok-hands.md"
    ).read_text(encoding="utf-8")
    cursor_hands = (
        ROOT / "harnesses" / "cognitive-lead-cursor" / "rules" / "cursor-hands.mdc"
    ).read_text(encoding="utf-8")
    assert "ignores `.mdc`" not in grok_doc
    assert "ignores `.mdc`" not in cursor_doc
    assert "| OpenCode contract says |" not in grok_hands
    assert "zac_guard_grok.py" in grok_hands
    assert "zac_guard_grok.py" in cursor_hands
    assert "does not run on that binary" in cursor_doc
    # The Cursor hook file stays for the Cursor CLI, so Grok must skip
    # scanning it while cursor_hook_entries is off instead of logging a
    # false hook load error.
    assert "[compat.cursor] hooks = false" in grok_hands
    assert "[compat.cursor] hooks = false" in grok_doc


def test_grok_and_gemini_autonomy_templates_and_timeouts():
    import tomllib

    grok_tpl_path = ROOT / "harnesses" / "cognitive-lead-grok" / "config.toml.template"
    grok_text = grok_tpl_path.read_text(encoding="utf-8")
    assert "[[permission.rules]]" in grok_text
    assert "rules = [" not in grok_text

    grok_cfg = tomllib.loads(grok_text)
    assert grok_cfg["agent"]["name"] == "cognitive-executor"
    # cursor_hook_entries stays off, and the Cursor hook file must not be
    # scanned: a scanned-but-skipped entry is reported as a load error.
    assert grok_cfg["compat"]["cursor"]["hooks"] is False
    rules = grok_cfg["permission"]["rules"]
    # grok 1.0.106 rejects tool "write" as an unknown variant (grok inspect
    # skips the rule); writes go through the "edit" tool variant.
    assert {"action": "allow", "tool": "write"} not in rules
    assert {"action": "allow", "tool": "edit"} in rules
    for pat in ("git add*", "git checkout*", "git commit*", "git push*"):
        assert {"action": "deny", "tool": "bash", "pattern": pat} in rules
    for pat in ("*git *add*", "*git *checkout*", "*git *commit*", "*git *push*"):
        assert {"action": "deny", "tool": "bash", "pattern": pat} in rules
    # Ask only for real rm -rf token commands: the old "*rm *" glob also
    # fired on words containing "rm " such as "confirm", proven live.
    assert {"action": "ask", "tool": "bash", "pattern": "*rm *"} not in rules
    assert {"action": "ask", "tool": "bash", "pattern": "rm -rf *"} in rules
    assert {"action": "ask", "tool": "bash", "pattern": "* rm -rf *"} in rules
    assert {"action": "ask", "tool": "bash", "pattern": "*/rm -rf *"} in rules
    assert {"action": "allow", "tool": "bash", "pattern": "*"} in rules
    assert grok_cfg["mcp_servers"]["telegram"]["tool_timeout_sec"] == 300

    gemini_tpl = json.loads(
        (
            ROOT / "harnesses" / "cognitive-lead-gemini" / "settings.json.template"
        ).read_text(encoding="utf-8")
    )
    assert gemini_tpl["general"]["defaultApprovalMode"] == "auto_edit"
    assert gemini_tpl["security"]["folderTrust"]["enabled"] is False


def test_harness_registry_manifest_uniqueness_and_negative_cases(tmp_path):
    """All 8 HARNESS_REGISTRY manifests validate cleanly and negative drift/collision/JSON errors trigger."""
    builder = _load(ROOT / "scripts" / "build_antigravity_plugin.py", "build_plugin")
    all_specs = list(builder.HARNESS_REGISTRY.values())
    assert len(all_specs) == 8
    assert builder.validate_manifests(all_specs) == []

    expected_names = {
        "cognitive-lead",
        "cognitive-lead-opencode",
        "cognitive-lead-cursor",
        "cognitive-lead-grok",
        "cognitive-lead-gemini",
        "cognitive-lead-claude",
        "cognitive-lead-codex",
        "cognitive-lead-muse",
    }
    assert {s.expected_manifest_name for s in all_specs} == expected_names

    for spec in all_specs:
        if spec.tier == "active":
            assert (spec.plugin_dir / "agents" / "cognitive-executor.md").is_file()

    # Negative 1: manifest name drift
    drift_dir = tmp_path / "drift"
    drift_dir.mkdir()
    (drift_dir / "plugin.json").write_text('{"name": "wrong-name"}', encoding="utf-8")
    drift_spec = builder.HarnessSpec(
        harness_id="drift",
        plugin_dir=drift_dir,
        manifest_path=Path("plugin.json"),
        expected_manifest_name="expected-name",
        cli_entrypoint="x",
        acp_entrypoint="x acp",
        tier="scaffold",
        generator=lambda: {},
        stale_roots=(),
    )
    orig_registry = dict(builder.HARNESS_REGISTRY)
    try:
        builder.HARNESS_REGISTRY["drift_test"] = drift_spec
        errs = builder.validate_manifests([drift_spec])
        assert any("MANIFEST_NAME_DRIFT" in e for e in errs)

        # Negative 2: duplicate manifest name collision
        (drift_dir / "plugin.json").write_text(
            '{"name": "cognitive-lead-cursor"}', encoding="utf-8"
        )
        errs_col = builder.validate_manifests([drift_spec])
        assert any("MANIFEST_COLLISION" in e for e in errs_col)

        # Negative 3: invalid JSON
        (drift_dir / "plugin.json").write_text("{bad json", encoding="utf-8")
        errs_json = builder.validate_manifests([drift_spec])
        assert any("MANIFEST_INVALID_JSON" in e for e in errs_json)
    finally:
        builder.HARNESS_REGISTRY.clear()
        builder.HARNESS_REGISTRY.update(orig_registry)


def test_claude_zac_guard_denies_git_writes_allows_mv_and_fails_closed():
    """Claude Code ZAC guard denies git writes (exit 2), allows git mv/status, and fails closed."""
    claude_guard = (
        ROOT / "harnesses" / "cognitive-lead-claude" / "scripts" / "zac_guard_claude.py"
    )
    mod = _load(claude_guard, "zac_guard_claude")
    for cmd in (
        "git add .",
        "git checkout -b x",
        "git commit -m x",
        "git push",
        "git -C /tmp push",
    ):
        code, out, err = mod.decide_claude(
            {"tool_name": "Bash", "tool_input": {"command": cmd}}
        )
        assert code == 2
        assert out["decision"] == "deny"
        assert out["hookSpecificOutput"]["permissionDecision"] == "deny"
        assert "Zero-Autonomous-Commit" in err

    for allowed in ("git mv a b", "git status"):
        code, out, err = mod.decide_claude(
            {"tool_name": "Bash", "tool_input": {"command": allowed}}
        )
        assert code == 0
        assert out["decision"] == "allow"
        assert err == ""

    # Fail-closed on malformed JSON via subprocess and non-dict tool_input
    code_bad, out_bad, _ = mod.decide_claude(
        {"tool_name": "Bash", "tool_input": "not-a-dict"}
    )
    assert code_bad == 2
    assert out_bad["decision"] == "deny"

    proc = subprocess.run(
        [sys.executable, str(claude_guard)],
        input="{malformed",
        text=True,
        capture_output=True,
    )
    assert proc.returncode == 2
    assert json.loads(proc.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny"


def test_shell_aliases_grok_omits_agent_dedups_always_approve_and_passes_daemon_subcmds():
    """grok() and grok-hands must omit --agent, avoid duplicate --always-approve, and pass agent-host/leader through."""
    # Separate lines so bash parses `grok-hands` after `source` defines the alias,
    # and export CL_DRY_RUN so the alias sits in command-name position.
    script = (
        f'set -u; shopt -s expand_aliases\nsource "{ALIASES!s}"\n'
        "export CL_DRY_RUN=1\n"
        "grok-hands\n"
        'grok --always-approve "hi"\n'
        "grok agent-host status\n"
        "grok leader list\n"
    )
    proc = subprocess.run(
        ["bash", "-c", script],
        capture_output=True,
        text=True,
        env={"PATH": "/usr/bin:/bin"},
    )
    assert proc.returncode == 0, proc.stderr
    lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
    assert lines == [
        "grok --always-approve",
        "grok --always-approve hi",
        "grok agent-host status",
        "grok leader list",
    ]


def test_grok_zac_guard_blocks_run_terminal_command_and_run_terminal_cmd():
    """zac_guard_grok.py and zac_guard.json must deny git writes on run_terminal_command and run_terminal_cmd."""
    hooks_cfg = json.loads(
        (ROOT / "harnesses" / "cognitive-lead-grok" / "hooks" / "zac_guard.json").read_text(
            encoding="utf-8"
        )
    )
    matcher = hooks_cfg["hooks"]["PreToolUse"][0]["matcher"]
    for tool_name in (
        "Bash",
        "bash",
        "shell",
        "run_command",
        "run_shell_command",
        "run_terminal_command",
        "run_terminal_cmd",
    ):
        assert tool_name in matcher.split("|"), f"matcher missing {tool_name}: {matcher!r}"

    guard_script = ROOT / "harnesses" / "cognitive-lead-grok" / "scripts" / "zac_guard_grok.py"
    for tool_name in ("run_terminal_command", "run_terminal_cmd", "Run_Terminal_Command"):
        for blocked_cmd in (
            "git add .",
            "git commit -m test",
            "git checkout main",
            "git push origin main",
            "git -C /tmp push",
        ):
            payload = json.dumps({"tool_name": tool_name, "tool_input": {"command": blocked_cmd}})
            proc = subprocess.run(
                [sys.executable, str(guard_script)],
                input=payload,
                capture_output=True,
                text=True,
            )
            assert proc.returncode == 2, f"{tool_name} / {blocked_cmd}: rc={proc.returncode} out={proc.stdout}"
            assert json.loads(proc.stdout)["decision"] == "deny"

        for allowed_cmd in ("git status", "git mv tasks/a.md tasks/b.md"):
            payload = json.dumps({"tool_name": tool_name, "tool_input": {"command": allowed_cmd}})
            proc = subprocess.run(
                [sys.executable, str(guard_script)],
                input=payload,
                capture_output=True,
                text=True,
            )
            assert proc.returncode == 0, f"{tool_name} / {allowed_cmd}: rc={proc.returncode}"
            assert json.loads(proc.stdout)["decision"] == "allow"


def test_grok_plugin_manifest_and_registry_match_live_contract():
    """Grok plugin.json must report 27+1 skills and HARNESS_REGISTRY['grok'] must omit --agent."""
    plugin = json.loads(
        (ROOT / "harnesses" / "cognitive-lead-grok" / "plugin.json").read_text(encoding="utf-8")
    )
    assert "27+1 skills" in plugin["description"]
    assert "25+1 skills" not in plugin["description"]

    builder_text = (ROOT / "scripts" / "build_antigravity_plugin.py").read_text(encoding="utf-8")
    grok_block = builder_text.split('"grok": HarnessSpec(', 1)[1].split('"gemini": HarnessSpec(', 1)[0]
    assert 'cli_entrypoint="grok --always-approve"' in grok_block
    assert 'acp_entrypoint="grok --no-auto-update agent --always-approve stdio"' in grok_block
    assert "--agent" not in grok_block
