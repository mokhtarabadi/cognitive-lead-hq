"""Regression tests for Antigravity ZAC guard."""
import importlib.util
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
GUARD = ROOT / "harnesses" / "cognitive-lead-agy" / "scripts" / "zac_guard.py"

spec = importlib.util.spec_from_file_location("zac_guard", GUARD)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def _decide(cmd):
    return mod.decide({"toolCall": {"name": "run_command", "args": {"CommandLine": cmd}}})


def test_deny_plain_add():
    assert _decide("git add .")["decision"] == "deny"


def test_deny_plain_commit():
    assert _decide('git commit -m "x"')["decision"] == "deny"


def test_deny_plain_checkout():
    assert _decide("git checkout main")["decision"] == "deny"


def test_deny_plain_push():
    assert _decide("git push")["decision"] == "deny"


def test_allow_mv():
    assert _decide("git mv old new")["decision"] == "allow"


def test_allow_status():
    assert _decide("git status")["decision"] == "allow"


def test_allow_stash_push_spec():
    assert _decide("git stash push -m wip")["decision"] == "allow"


def test_deny_absolute_path():
    assert _decide("/usr/bin/git add .")["decision"] == "deny"


def test_deny_equals_flag():
    assert _decide("git --git-dir=/tmp/.git commit -m x")["decision"] == "deny"


def test_deny_dash_c_flag():
    assert _decide("git -c core.hooksPath=/dev/null commit -m x")["decision"] == "deny"


def test_deny_chained():
    assert _decide("echo hi && git push")["decision"] == "deny"


def test_ask_non_string():
    payload = {"toolCall": {"name": "run_command", "args": {"CommandLine": ["git", "add"]}}}
    assert mod.decide(payload)["decision"] == "ask"


def test_ask_malformed():
    assert mod.decide(["not", "a", "dict"])["decision"] == "ask"


def test_split_skill_empty_body_raises_system_exit(tmp_path):
    import pytest
    import sys

    scripts_dir = str(ROOT / "scripts")
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    import build_antigravity_plugin as builder

    empty_skill = tmp_path / "SKILL.md"
    empty_skill.write_text("---\nname: empty\ndescription: x\n---\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="empty skill body"):
        builder.split_skill(empty_skill)


def test_antigravity_executor_frontmatter_and_plugin_logo():
    import json

    plugin_dir = ROOT / "harnesses" / "cognitive-lead-agy"
    manifest = json.loads((plugin_dir / "plugin.json").read_text(encoding="utf-8"))
    assert manifest.get("logo") == "assets/logo.svg"
    assert (plugin_dir / manifest["logo"]).is_file()

    executor_md = (plugin_dir / "agents" / "cognitive-executor.md").read_text(encoding="utf-8")
    frontmatter = executor_md.split("---", 2)[1]
    for required_tool in ("read_file", "write_file", "edit_file", "run_command", "update_steps"):
        assert f"- {required_tool}" in frontmatter
    assert "inheritMcp:" not in frontmatter
    assert "inheritCustomizations:" not in frontmatter
    assert "call_mcp_tool" not in frontmatter


def test_antigravity_autonomy_template_and_telegram_timeout():
    import json

    plugin_dir = ROOT / "harnesses" / "cognitive-lead-agy"
    tpl_path = plugin_dir / "settings.json.template"
    assert tpl_path.is_file(), "settings.json.template must exist"
    tpl = json.loads(tpl_path.read_text(encoding="utf-8"))
    assert tpl.get("agentMode") == "auto"
    assert tpl.get("usageIndicators") == ["context", "quota", "reset"]

    allow = tpl["permissions"]["allow"]
    for grant in ("read_file(*)", "write_file(*)", "command(*)"):
        assert grant in allow, f"missing {grant} in permissions.allow"
    # agy 1.5.30 ignores bare names ("write_file") as invalid grant strings.
    # edit_file and run_command are tools covered by write_file(*) and command(*).
    for bare in ("read_file", "write_file", "edit_file", "run_command", "update_steps"):
        assert bare not in allow, f"bare grant {bare} is ignored by agy"
    assert "command(*)" in allow
    for srv in ("context", "lint", "web", "telegram", "planner"):
        assert f"mcp(cognitive-lead_{srv}/*)" in allow
    assert "mcp(cognitive-lead_brain/*)" not in allow
    assert any(entry.startswith("mcp(cognitive-lead_memory/") for entry in allow)

    deny = tpl["permissions"]["deny"]
    for cmd in ("command(git add)", "command(git checkout)", "command(git commit)", "command(git push)"):
        assert cmd in deny
    ask = tpl["permissions"]["ask"]
    assert "command(rm)" in ask
    assert "command(rm -rf)" in ask
    assert any(entry.startswith("command(regex:") and "rm" in entry for entry in ask)
    assert any(
        entry.startswith("command(regex:") and "add|checkout|commit|push" in entry for entry in deny
    )
    assert "command(*)" not in deny
    assert not any(entry.startswith("command(regex:") for entry in allow)

    mcp_cfg = json.loads((plugin_dir / "mcp_config.json").read_text(encoding="utf-8"))
    assert mcp_cfg["mcpServers"]["telegram"]["timeoutSeconds"] == 300

    hands_rule = (plugin_dir / "rules" / "antigravity-hands.md").read_text(encoding="utf-8")
    assert ".agents/skills/" not in hands_rule


def _run_agy_alias(
    args: str, extra_env: dict[str, str] | None = None
) -> subprocess.CompletedProcess[str]:
    """Invoke the sourced `agy` shell wrapper under CL_DRY_RUN=1 and strict `set -u`."""
    env = {"PATH": "/usr/bin:/bin", "CL_DRY_RUN": "1"}
    if extra_env:
        env.update(extra_env)
    script = f'set -u; source "{ROOT / "scripts" / "shell-aliases.sh"}"; {args}'
    return subprocess.run(
        ["bash", "-c", script],
        capture_output=True,
        text=True,
        env=env,
    )


def test_shell_aliases_agy_omits_skip_permissions_by_default_and_supports_opt_in():
    """Interactive agy() must keep settings.json ZAC denies active unless AGY_SKIP_PERMISSIONS=1."""
    # Default interactive invocation injects --agent cognitive-executor without skip-permissions.
    default_run = _run_agy_alias("agy")
    assert default_run.returncode == 0, default_run.stderr
    assert default_run.stdout.strip() == "agy --agent cognitive-executor"
    assert "--dangerously-skip-permissions" not in default_run.stdout

    # Explicit --agent override must work cleanly under `set -u` without empty-array expansion errors.
    custom_agent = _run_agy_alias("agy --agent custom-agent")
    assert custom_agent.returncode == 0, custom_agent.stderr
    assert custom_agent.stdout.strip() == "agy --agent custom-agent"

    # Explicit opt-in via AGY_SKIP_PERMISSIONS=1 adds the flag once.
    opt_in = _run_agy_alias("agy", {"AGY_SKIP_PERMISSIONS": "1"})
    assert opt_in.returncode == 0, opt_in.stderr
    assert opt_in.stdout.strip() == "agy --agent cognitive-executor --dangerously-skip-permissions"

    # Passing the flag explicitly with AGY_SKIP_PERMISSIONS=1 must not duplicate it.
    no_dup = _run_agy_alias("agy --dangerously-skip-permissions", {"AGY_SKIP_PERMISSIONS": "1"})
    assert no_dup.returncode == 0, no_dup.stderr
    assert no_dup.stdout.count("--dangerously-skip-permissions") == 1

    # ACP and Brain launchers must NEVER inherit AGY_SKIP_PERMISSIONS=1.
    acp_run = _run_agy_alias("agy acp", {"AGY_SKIP_PERMISSIONS": "1"})
    assert acp_run.returncode == 0, acp_run.stderr
    assert acp_run.stdout.strip() == "agy acp --agent cognitive-executor"

    brain_run = _run_agy_alias("agy-brain", {"AGY_SKIP_PERMISSIONS": "1"})
    assert brain_run.returncode == 0, brain_run.stderr
    assert brain_run.stdout.strip() == "agy --agent cognitive-brain"


def test_shell_aliases_agy_passes_login_logout_usage_through():
    """Auth, usage, plugin, mcp, and help/version subcommands must pass through untouched."""
    for subcmd in ("login --status", "logout", "usage", "plugin list", "mcp list", "--version"):
        proc = _run_agy_alias(f"agy {subcmd}", {"AGY_SKIP_PERMISSIONS": "1"})
        assert proc.returncode == 0, f"{subcmd}: {proc.stderr}"
        assert proc.stdout.strip() == f"agy {subcmd}"


def test_llm_txt_antigravity_settings_matches_template_json():
    """LLM.txt section 7.11 settings.json example must equal harnesses/cognitive-lead-agy/settings.json.template."""
    llm_text = (ROOT / "LLM.txt").read_text(encoding="utf-8")
    section_match = re.search(
        r"(?ms)^## 7\.11\. Antigravity Global Install.*?```json\s*(\{.*?\})\s*```",
        llm_text,
    )
    assert section_match is not None, "LLM.txt section 7.11 JSON block not found"
    llm_cfg = json.loads(section_match.group(1))
    tpl_cfg = json.loads(
        (ROOT / "harnesses" / "cognitive-lead-agy" / "settings.json.template").read_text(
            encoding="utf-8"
        )
    )
    assert llm_cfg == tpl_cfg


def test_antigravity_readme_documents_three_agents_and_27_skills():
    """harnesses/cognitive-lead-agy/README.md must list all 3 agents and 27 bundled skills."""
    readme = (ROOT / "harnesses" / "cognitive-lead-agy" / "README.md").read_text(encoding="utf-8")
    assert "agents/cognitive-executor.md" in readme
    assert "agents/cognitive-discovery.md" in readme
    assert "agents/cognitive-brain.md" in readme
    assert "27" in readme and "references/continued-1.md" in readme
