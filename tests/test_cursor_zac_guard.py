"""Regression tests for Cursor ZAC guard and multi-provider plugin builder."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CURSOR_GUARD = (
    ROOT / "harnesses" / "cognitive-lead-cursor" / "scripts" / "zac_guard_cursor.py"
)


def _load_guard():
    spec = importlib.util.spec_from_file_location("zac_guard_cursor", CURSOR_GUARD)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _decide(cmd):
    mod = _load_guard()
    return mod.decide({"command": cmd})


def test_deny_plain_add():
    res = _decide("git add .")
    assert res["permission"] == "deny"
    assert "user_message" in res and "agent_message" in res


def test_deny_plain_commit():
    assert _decide('git commit -m "x"')["permission"] == "deny"


def test_deny_plain_checkout():
    assert _decide("git checkout main")["permission"] == "deny"


def test_deny_plain_push():
    assert _decide("git push")["permission"] == "deny"


def test_allow_mv():
    assert _decide("git mv old new")["permission"] == "allow"


def test_allow_status():
    assert _decide("git status")["permission"] == "allow"


def test_allow_stash_push_spec():
    assert _decide("git stash push -m wip")["permission"] == "allow"


def test_deny_absolute_path():
    assert _decide("/usr/bin/git add .")["permission"] == "deny"


def test_deny_equals_flag():
    assert _decide("git --git-dir=/tmp/.git commit -m x")["permission"] == "deny"


def test_deny_dash_c_flag():
    assert _decide("git -c core.hooksPath=/dev/null commit -m x")["permission"] == "deny"


def test_deny_chained():
    assert _decide("echo hi && git push")["permission"] == "deny"


def test_ask_non_string():
    mod = _load_guard()
    assert mod.decide({"command": ["git", "add"]})["permission"] == "ask"


def test_ask_malformed():
    mod = _load_guard()
    assert mod.decide(["not", "a", "dict"])["permission"] == "ask"


def test_cli_exit_code_2_on_deny():
    proc = subprocess.run(
        [sys.executable, str(CURSOR_GUARD)],
        input=json.dumps({"command": "git add ."}),
        text=True,
        capture_output=True,
    )
    assert proc.returncode == 2
    assert json.loads(proc.stdout)["permission"] == "deny"


def test_cli_exit_code_0_on_allow():
    proc = subprocess.run(
        [sys.executable, str(CURSOR_GUARD)],
        input=json.dumps({"command": "git mv a b"}),
        text=True,
        capture_output=True,
    )
    assert proc.returncode == 0
    assert json.loads(proc.stdout)["permission"] == "allow"


def test_builder_emits_cursor_targets():
    scripts_dir = str(ROOT / "scripts")
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    import build_antigravity_plugin as builder

    cursor_files = builder.expected_cursor_files()
    cursor_plugin = ROOT / "harnesses" / "cognitive-lead-cursor"
    assert (cursor_plugin / "agents" / "cognitive-discovery.md") in cursor_files
    assert (cursor_plugin / "skills" / "cognitive-executor" / "SKILL.md") in cursor_files
    assert (cursor_plugin / "skills" / "react-vite" / "SKILL.md") in cursor_files
    assert (cursor_plugin / "skills" / "react-vite" / "references" / "continued-1.md") not in cursor_files


def test_home_hook_command_uses_cursor_home_cwd():
    plugin = json.loads((ROOT / "harnesses/cognitive-lead-cursor/hooks/hooks.json").read_text())
    home = json.loads((ROOT / "harnesses/cognitive-lead-cursor/hooks/hooks.home.json").read_text())
    assert plugin["hooks"]["beforeShellExecution"][0]["command"] == "python3 ./scripts/zac_guard_cursor.py"
    assert home["hooks"]["beforeShellExecution"][0]["command"] == "python3 ./hooks/zac_guard_cursor.py"
    doc = (ROOT / "docs" / "cursor.md").read_text(encoding="utf-8")
    assert "hooks/hooks.home.json ~/.cursor/hooks.json" in doc
    assert "hooks/hooks.json ~/.cursor/hooks.json" not in doc


def test_cursor_autonomy_permissions_template_and_opencode_external_dirs():
    tpl_path = ROOT / "harnesses" / "cognitive-lead-cursor" / "cli-config.permissions.json"
    assert tpl_path.is_file(), "cli-config.permissions.json must exist"
    tpl = json.loads(tpl_path.read_text(encoding="utf-8"))
    assert tpl.get("approvalMode") == "allowlist"

    allow = tpl["permissions"]["allow"]
    for entry in ("Read(**)", "Write(**)", "Shell(*)"):
        assert entry in allow
    for srv in ("context", "lint", "web", "telegram", "planner"):
        assert f"Mcp({srv}:*)" in allow
    assert "Mcp(brain:*)" not in allow
    assert any(entry.startswith("Mcp(memory:") for entry in allow)

    deny = tpl["permissions"]["deny"]
    for entry in (
        "Shell(git add)",
        "Shell(git add *)",
        "Shell(git checkout)",
        "Shell(git checkout *)",
        "Shell(git commit)",
        "Shell(git commit *)",
        "Shell(git push)",
        "Shell(git push *)",
        "Shell(rm -rf *)",
    ):
        assert entry in deny

    opencode_cfg = json.loads((ROOT / "opencode.json").read_text(encoding="utf-8"))
    ext_dirs = opencode_cfg["permission"]["external_directory"]
    assert ext_dirs.get("*") == "ask"
    expected_dirs = (
        "*/.config/opencode/**",
        "*/.config/zed/**",
        "*/.config/systemd/user/**",
        "*/.cursor/**",
        "*/.grok/**",
        "*/.gemini/**",
    )
    for d in expected_dirs:
        assert ext_dirs.get(d) == "allow", f"opencode.json missing external_directory allow for {d}"

    executor_md = (ROOT / "agents" / "cognitive-executor.md").read_text(encoding="utf-8")
    frontmatter = executor_md.split("---", 2)[1]
    for d in expected_dirs:
        assert d in frontmatter, f"cognitive-executor.md missing external_directory allow for {d}"


def test_cursor_plugin_description_names_current_mcp_and_skill_counts():
    """Cursor plugin metadata must name 7 MCP servers and 27+1 skills."""
    plugin = json.loads(
        (ROOT / "harnesses/cognitive-lead-cursor/.cursor-plugin/plugin.json").read_text(
            encoding="utf-8"
        )
    )
    assert "7 MCP servers" in plugin["description"]
    assert "26+1 skills" in plugin["description"]
    assert "8 MCP servers" not in plugin["description"]
    assert "25+1 skills" not in plugin["description"]
