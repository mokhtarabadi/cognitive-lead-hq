"""Regression tests for Grok TUI, Gemini CLI adapters, and bash launcher aliases."""

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GROK_GUARD = (
    ROOT
    / ".agents"
    / "plugins"
    / "cognitive-lead-grok"
    / "scripts"
    / "zac_guard_grok.py"
)
GEMINI_GUARD = (
    ROOT
    / ".agents"
    / "plugins"
    / "cognitive-lead-gemini"
    / "scripts"
    / "zac_guard_gemini.py"
)
ALIASES = ROOT / "scripts" / "shell-aliases.sh"


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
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
    grok_root = ROOT / ".agents" / "plugins" / "cognitive-lead-grok"
    gemini_root = ROOT / ".agents" / "plugins" / "cognitive-lead-gemini"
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
                "CL_DRY_RUN=1 gemini --approval-mode=plan 'hi'"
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
        and "--dangerously-skip-permissions" in lines[1]
    )
    assert "--agent custom" in lines[2] and "--agent cognitive-executor" not in lines[2]
    assert lines[3] == "agent mcp list"
    assert (
        "--force" in lines[4] and "--approve-mcps" in lines[4] and "--trust" in lines[4]
    )
    assert lines[5] == "grok update"
    assert "--always-approve" in lines[6]
    assert lines[7] == "gemini extensions list"
    assert "--approval-mode=yolo" in lines[8] and "--skip-trust" in lines[8]
    assert "--approval-mode=plan" in lines[9] and "--approval-mode=yolo" not in lines[9]


def test_gemini_extension_manifest_omits_unsupported_trust_key():
    manifest = json.loads(
        (
            ROOT
            / ".agents"
            / "plugins"
            / "cognitive-lead-gemini"
            / "gemini-extension.json"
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
        ROOT / ".agents" / "plugins" / "cognitive-lead-grok" / "rules" / "grok-hands.md"
    ).read_text(encoding="utf-8")
    cursor_hands = (
        ROOT
        / ".agents"
        / "plugins"
        / "cognitive-lead-cursor"
        / "rules"
        / "cursor-hands.mdc"
    ).read_text(encoding="utf-8")
    assert "ignores `.mdc`" not in grok_doc
    assert "ignores `.mdc`" not in cursor_doc
    assert "| OpenCode contract says |" not in grok_hands
    assert "zac_guard_grok.py" in grok_hands
    assert "zac_guard_grok.py" in cursor_hands
    assert "does not run on that binary" in cursor_doc


def test_grok_and_gemini_autonomy_templates_and_timeouts():
    import tomllib

    grok_tpl_path = (
        ROOT / ".agents" / "plugins" / "cognitive-lead-grok" / "config.toml.template"
    )
    grok_text = grok_tpl_path.read_text(encoding="utf-8")
    assert "[[permission.rules]]" in grok_text
    assert "rules = [" not in grok_text

    grok_cfg = tomllib.loads(grok_text)
    assert grok_cfg["agent"]["name"] == "cognitive-executor"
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
            ROOT
            / ".agents"
            / "plugins"
            / "cognitive-lead-gemini"
            / "settings.json.template"
        ).read_text(encoding="utf-8")
    )
    assert gemini_tpl["general"]["defaultApprovalMode"] == "auto_edit"
    assert gemini_tpl["security"]["folderTrust"]["enabled"] is False
