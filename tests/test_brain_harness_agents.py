"""Regression tests for the prompt-only cognitive-brain harness agents."""

import importlib.util
import json
import shlex
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
BUILDER_PATH = ROOT / "scripts" / "build_antigravity_plugin.py"
ALIASES = ROOT / "scripts" / "shell-aliases.sh"


def _load_builder():
    spec = importlib.util.spec_from_file_location(
        "build_antigravity_plugin_brain", BUILDER_PATH
    )
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


builder = _load_builder()


def _body_after_frontmatter(text: str) -> str:
    parts = text.split("---\n")
    assert parts[0] == "", "agent file must start with a frontmatter fence"
    body = "---\n".join(parts[2:])
    if body.startswith("\n"):
        body = body[1:]
    return body


def test_brain_expected_files_emitted_for_all_supporting_harnesses():
    agy = builder.expected_files()
    assert builder.PLUGIN / "agents" / "cognitive-brain.md" in agy

    grok = builder.expected_grok_files()
    assert builder.GROK_PLUGIN / "agents" / "cognitive-brain.md" in grok

    opencode = builder.expected_opencode_files()
    assert opencode[builder.OPENCODE_PLUGIN / "agents" / "cognitive-brain.md"]
    assert opencode[
        builder.OPENCODE_PLUGIN / "brain-profile" / "agents" / "cognitive-brain.md"
    ]
    assert opencode[builder.OPENCODE_PLUGIN / "brain-profile" / "opencode.json"]
    assert opencode[
        builder.OPENCODE_PLUGIN
        / "brain-profile"
        / ".opencode"
        / "agents"
        / "cognitive-brain.md"
    ]
    assert opencode[
        builder.OPENCODE_PLUGIN / "brain-profile" / ".opencode" / "opencode.json"
    ]

    gemini = builder.expected_gemini_files()
    assert builder.GEMINI_PLUGIN / "prompts" / "system-prompt.md" in gemini
    assert builder.GEMINI_PLUGIN / "settings.brain.json" in gemini

    claude = builder.expected_claude_files()
    assert builder.CLAUDE_PLUGIN / "prompts" / "system-prompt.md" in claude
    assert claude[builder.CLAUDE_PLUGIN / "scripts" / "launch-brain.sh"]


def test_brain_agent_bodies_byte_identical_to_manual_prompt():
    # Brain bodies are unified prompt + OpenUI skill via _brain_prompt_body(),
    # with zero MCP tools and no brain-viewer output contract.
    expected = [
        builder.expected_files()[builder.PLUGIN / "agents" / "cognitive-brain.md"],
        builder.expected_grok_files()[
            builder.GROK_PLUGIN / "agents" / "cognitive-brain.md"
        ],
        builder.expected_opencode_files()[
            builder.OPENCODE_PLUGIN / "agents" / "cognitive-brain.md"
        ],
        builder.expected_opencode_files()[
            builder.OPENCODE_PLUGIN / "brain-profile" / "agents" / "cognitive-brain.md"
        ],
        builder.expected_cursor_files()[
            builder.CURSOR_PLUGIN / "agents" / "cognitive-brain.md"
        ],
    ]
    expected_body = builder._brain_prompt_body()
    for data in expected:
        text = data.decode("utf-8")
        assert _body_after_frontmatter(text) == expected_body
        assert "<harness-name>" not in text
        assert "<brain_viewer_output_contract>" not in text
        assert "render_output" not in text
        assert "OpenUI Lang 1.0" in text
        assert "root = Stack" in text
        assert "platform layer (generated; edit the OpenCode source" not in text

    prompt_bytes = builder._system_prompt_body().encode("utf-8")
    gemini = builder.expected_gemini_files()
    assert (
        gemini[builder.GEMINI_PLUGIN / "prompts" / "system-prompt.md"]
        == prompt_bytes
    )
    assert gemini[
        builder.GEMINI_PLUGIN / "prompts" / "brain.md"
    ] == expected_body.encode("utf-8")
    assert builder.GEMINI_PLUGIN / "prompts" / "brain-viewer.md" not in gemini
    claude = builder.expected_claude_files()
    assert (
        claude[builder.CLAUDE_PLUGIN / "prompts" / "system-prompt.md"]
        == prompt_bytes
    )
    assert claude[
        builder.CLAUDE_PLUGIN / "prompts" / "brain.md"
    ] == expected_body.encode("utf-8")
    assert builder.CLAUDE_PLUGIN / "prompts" / "brain-viewer.md" not in claude


def test_brain_on_disk_agents_match_generator_output():
    agy_path = builder.PLUGIN / "agents" / "cognitive-brain.md"
    assert agy_path.read_bytes() == builder.expected_files()[agy_path]
    grok_path = builder.GROK_PLUGIN / "agents" / "cognitive-brain.md"
    assert grok_path.read_bytes() == builder.expected_grok_files()[grok_path]
    oc_path = builder.OPENCODE_PLUGIN / "agents" / "cognitive-brain.md"
    assert oc_path.read_bytes() == builder.expected_opencode_files()[oc_path]


def test_brain_dialect_zero_tool_and_replacement_fields():
    agy_text = builder.expected_files()[
        builder.PLUGIN / "agents" / "cognitive-brain.md"
    ].decode("utf-8")
    assert "tools: []" in agy_text
    assert "excludeDefaultComponents: true" in agy_text
    assert 'commandExecutionPolicy: "off"' in agy_text
    assert "inheritMcp: false" in agy_text
    assert "mcpServers:" not in agy_text
    assert "brain-viewer" not in agy_text
    assert "inheritCustomizations: false" in agy_text
    assert "mainAgent: true" in agy_text

    grok_text = builder.expected_grok_files()[
        builder.GROK_PLUGIN / "agents" / "cognitive-brain.md"
    ].decode("utf-8")
    assert "promptMode: full" in grok_text
    assert "tools: []" in grok_text
    assert "brain-viewer" not in grok_text
    assert "agentsMd: false" in grok_text
    assert "completionRequirement" not in grok_text

    oc_text = builder.expected_opencode_files()[
        builder.OPENCODE_PLUGIN / "agents" / "cognitive-brain.md"
    ].decode("utf-8")
    assert "mode: primary" in oc_text
    assert "effect: deny" in oc_text
    assert "brain-viewer" not in oc_text
    assert "brain_viewer" not in oc_text

    profile = json.loads(builder.OPENCODE_BRAIN_CONFIG_JSON)
    assert profile["default_agent"] == "cognitive-brain"
    assert "mcp" not in profile

    settings = json.loads(builder.GEMINI_BRAIN_SETTINGS_JSON)
    assert settings["tools"]["core"] == []
    assert "mcp" not in settings["tools"]
    assert settings["mcp"]["allowed"] == []
    assert "mcpServers" not in settings
    assert settings["context"]["fileName"] == ["__cognitive_brain_no_context__.md"]
    assert settings["context"]["memoryBoundaryMarkers"] == []

    launch = builder.CLAUDE_LAUNCH_BRAIN_SH
    assert "--system-prompt-file" in launch
    assert "prompts/brain.md" in launch
    assert '--tools ""' in launch
    assert "--strict-mcp-config" in launch
    assert "brain-viewer" not in launch
    assert '--setting-sources ""' in launch


def test_launch_brain_script_passes_bash_syntax(tmp_path):
    on_disk = builder.CLAUDE_PLUGIN / "scripts" / "launch-brain.sh"
    result = subprocess.run(
        ["bash", "-n", str(on_disk)], capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr

    generated = tmp_path / "launch-brain.sh"
    generated.write_text(builder.CLAUDE_LAUNCH_BRAIN_SH, encoding="utf-8")
    result = subprocess.run(
        ["bash", "-n", str(generated)], capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr


def test_manual_prompt_body_rejects_minijinja_delimiter(tmp_path, monkeypatch):
    poisoned = tmp_path / "system-prompt.md"
    poisoned.write_text("prompt with ${{ delimiter\n", encoding="utf-8")
    monkeypatch.setattr(builder, "SYSTEM_PROMPT", poisoned)
    with pytest.raises(SystemExit):
        builder._system_prompt_body()


def test_manual_prompt_body_rejects_gemini_substitution_token(tmp_path, monkeypatch):
    poisoned = tmp_path / "system-prompt.md"
    poisoned.write_text("prompt with ${AgentSkills} token\n", encoding="utf-8")
    monkeypatch.setattr(builder, "SYSTEM_PROMPT", poisoned)
    with pytest.raises(SystemExit):
        builder._system_prompt_body()


def test_manual_prompt_body_rejects_unresolved_mode_tag(tmp_path, monkeypatch):
    poisoned = tmp_path / "system-prompt.md"
    poisoned.write_text("<!--MODE:manual--> leftover\n", encoding="utf-8")
    monkeypatch.setattr(builder, "SYSTEM_PROMPT", poisoned)
    with pytest.raises(SystemExit):
        builder._system_prompt_body()


def test_brain_agents_listed_in_plugin_manifests():
    for plugin_dir in (builder.GROK_PLUGIN, builder.OPENCODE_PLUGIN):
        manifest = json.loads((plugin_dir / "plugin.json").read_text(encoding="utf-8"))
        assert "agents/cognitive-brain.md" in manifest["agents"]


def test_main_opencode_template_keeps_executor_as_defaults():
    template = (builder.OPENCODE_PLUGIN / "opencode.json.template").read_text(
        encoding="utf-8"
    )
    assert '"default_agent": "cognitive-executor"' in template


def test_brain_launchers_dry_run_no_auto_approve_flags():
    script = (
        f"source {ALIASES}; "
        "CL_DRY_RUN=1 agy-brain hi; "
        "CL_DRY_RUN=1 grok-brain hi; "
        "CL_DRY_RUN=1 gemini-brain hi; "
        "CL_DRY_RUN=1 oc-brain hi; "
        "CL_DRY_RUN=1 claude-brain hi"
    )
    result = subprocess.run(["bash", "-c", script], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    lines = [line for line in result.stdout.splitlines() if line.strip()]
    assert len(lines) == 5, result.stdout
    assert "agy --agent cognitive-brain hi" in lines[0]
    assert "--agent cognitive-brain" in lines[1]
    assert "--cwd" in lines[1]
    assert "brain-profile" in lines[1] or "grok-brain" in lines[1]
    assert "--disallowed-tools" in lines[1]
    assert "--disable-web-search" in lines[1]
    assert "-e none" in lines[2]
    assert lines[3].startswith("opencode")
    assert "launch-brain.sh" in lines[4]
    forbidden = (
        "--dangerously-skip-permissions",
        "--always-approve",
        "--approval-mode=yolo",
        "--yolo",
        "--approve-mcps",
    )
    for line in lines:
        for flag in forbidden:
            assert flag not in line, f"auto-approve flag leaked: {line}"


def _executor_copies() -> list[Path]:
    """Return the source executor and every generated Hands copy."""
    copies = [ROOT / "agents" / "cognitive-executor.md"]
    copies.extend(sorted((ROOT / "harnesses").glob("*/agents/cognitive-executor.md")))
    copies.extend(
        sorted((ROOT / "harnesses").glob("*/skills/cognitive-executor/SKILL.md"))
    )
    return copies


def test_headless_external_brain_turn_contract_removed_from_executor_and_harnesses():
    """Hands stays manual by default (or MCP brain_turn in automatic mode) with no headless Brain pipe."""
    forbidden = (
        "Headless External Brain Turns (Manual Mode CLI Path)",
        "render_output",
        "brain-viewer",
    )
    copies = _executor_copies()
    expected_rel = [
        "agents/cognitive-executor.md",
        "harnesses/cognitive-lead-agy/agents/cognitive-executor.md",
        "harnesses/cognitive-lead-cursor/agents/cognitive-executor.md",
        "harnesses/cognitive-lead-gemini/agents/cognitive-executor.md",
        "harnesses/cognitive-lead-grok/agents/cognitive-executor.md",
        "harnesses/cognitive-lead-opencode/agents/cognitive-executor.md",
        "harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md",
        "harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md",
        "harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md",
    ]
    assert [str(path.relative_to(ROOT)) for path in copies] == expected_rel
    for path in copies:
        text = path.read_text(encoding="utf-8")
        for phrase in forbidden:
            assert phrase not in text, (
                f"{path.relative_to(ROOT)} still contains {phrase!r}"
            )


def test_prompt_only_brain_launchers_do_not_carry_the_headless_permission_flag():
    """Interactive brain launchers and configs stay free of auto-approve flags.

    The Hands agy() wrapper omits --dangerously-skip-permissions by default
    (requiring explicit AGY_SKIP_PERMISSIONS=1 opt-in) and injects
    --agent cognitive-executor only when --agent is absent. Headless Brain
    turns stay completely isolated from the Hands wrapper via agy-brain().
    """
    text = ALIASES.read_text(encoding="utf-8")
    # Isolate each prompt-only function from the Hands wrappers above it.
    start = text.index("agy-brain()")
    brain_block = text[start:]
    for name in ("agy-brain", "grok-brain", "gemini-brain", "oc-brain", "claude-brain"):
        assert f"{name}()" in brain_block
    forbidden_flags = (
        "--dangerously-skip-permissions",
        "--always-approve",
        "--yolo",
        "--approval-mode=yolo",
        "--force",
        "--approve-mcps",
        "--permission-mode",
    )
    for flag in forbidden_flags:
        assert flag not in brain_block, f"flag leaked into brain launchers: {flag}"

    # Underlying harness brain scripts and configs must also stay free of auto-approve flags.
    claude_launch = (builder.CLAUDE_PLUGIN / "scripts" / "launch-brain.sh").read_text(
        encoding="utf-8"
    )
    for flag in forbidden_flags:
        assert flag not in claude_launch, f"flag leaked into launch-brain.sh: {flag}"

    gemini_settings_text = (builder.GEMINI_PLUGIN / "settings.brain.json").read_text(
        encoding="utf-8"
    )
    for token in (
        "--dangerously-skip-permissions",
        "yolo",
        "auto_edit",
        "always-proceed",
        "defaultApprovalMode",
    ):
        assert token not in gemini_settings_text, (
            f"auto-approve token leaked into settings.brain.json: {token}"
        )

    opencode_brain_cfg = (
        builder.OPENCODE_PLUGIN / "brain-profile" / "opencode.json"
    ).read_text(encoding="utf-8")
    for token in ("dangerously-skip-permissions", "always-proceed"):
        assert token not in opencode_brain_cfg

    for brain_agent in (
        builder.PLUGIN / "agents" / "cognitive-brain.md",
        builder.GROK_PLUGIN / "agents" / "cognitive-brain.md",
    ):
        frontmatter = brain_agent.read_text(encoding="utf-8").split("---\n")[1]
        for token in ("dangerously-skip-permissions", "always-proceed"):
            assert token not in frontmatter

    # Hands agy() omits --dangerously-skip-permissions by default (opt-in only via
    # AGY_SKIP_PERMISSIONS=1) and gates --agent cognitive-executor on _cl_has_flag "--agent".
    agy_fn = text.split("agy()", 1)[1].split("\nagent()", 1)[0]
    assert '_cl_has_flag "--agent"' in agy_fn
    assert "--agent cognitive-executor" in agy_fn
    assert "AGY_SKIP_PERMISSIONS" in agy_fn

    # Dry-run proves neither default agy nor agy-brain injects --dangerously-skip-permissions.
    probe = subprocess.run(
        [
            "bash",
            "-c",
            (
                f"source {ALIASES}; "
                "CL_DRY_RUN=1 agy --agent cognitive-brain --input-format stream-json; "
                "CL_DRY_RUN=1 agy-brain --input-format stream-json"
            ),
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    assert probe.returncode == 0, probe.stderr
    wrapper_line, brain_line = [
        line for line in probe.stdout.splitlines() if line.strip()
    ]
    assert "--dangerously-skip-permissions" not in wrapper_line
    assert "--agent cognitive-executor" not in wrapper_line
    assert "--dangerously-skip-permissions" not in brain_line
    assert "agy --agent cognitive-brain --input-format stream-json" == brain_line


def test_all_eight_harnesses_ship_zero_tool_brain_artifacts():
    """Verify Cursor, Codex, and Muse also ship zero-tool Brain artifacts for 8-harness uniformity."""
    cursor_brain = builder.CURSOR_PLUGIN / "agents" / "cognitive-brain.md"
    assert cursor_brain.is_file()
    assert "readonly: true" in cursor_brain.read_text(encoding="utf-8")

    for plugin_dir in (
        builder.CLAUDE_PLUGIN,
        builder.CODEX_PLUGIN,
        builder.MUSE_PLUGIN,
    ):
        assert (plugin_dir / "prompts" / "brain.md").is_file()
        assert (plugin_dir / "prompts" / "system-prompt.md").is_file()
        assert not (plugin_dir / "prompts" / "system-prompt.manual.md").exists()


def test_grok_brain_launcher_fails_closed_on_missing_or_empty_profile(tmp_path):
    """Verify grok-brain returns non-zero without printing a launch command when profile files fail validation."""
    quoted_aliases = shlex.quote(str(ALIASES))
    quoted_root = shlex.quote(str(tmp_path))
    empty_home = tmp_path / "empty-home"
    empty_home.mkdir()
    quoted_home = shlex.quote(str(empty_home))

    missing = subprocess.run(
        [
            "bash",
            "-c",
            f"HOME={quoted_home}; source {quoted_aliases}; _CL_REPO_ROOT={quoted_root}; CL_DRY_RUN=1 grok-brain hi",
        ],
        capture_output=True,
        text=True,
    )
    assert missing.returncode != 0
    assert missing.stdout == ""
    assert "missing or empty" in missing.stderr

    profile = tmp_path / "harnesses" / "cognitive-lead-grok" / "brain-profile"
    cfg = profile / ".grok" / "config.toml"
    tools = profile / "disallowed-tools.txt"
    cfg.parent.mkdir(parents=True, exist_ok=True)
    cfg.write_text(
        '[mcp_servers.browser]\nurl = "http://127.0.0.1:9/mcp"\nenabled = false\n',
        encoding="utf-8",
    )

    for bad_tools in (
        "   \n",
        "search_tool,,use_tool\n",
        ",search_tool\n",
        "search_tool,\n",
    ):
        tools.write_text(bad_tools, encoding="utf-8")
        res = subprocess.run(
            [
                "bash",
                "-c",
                f"HOME={quoted_home}; source {quoted_aliases}; _CL_REPO_ROOT={quoted_root}; CL_DRY_RUN=1 grok-brain hi",
            ],
            capture_output=True,
            text=True,
        )
        assert res.returncode != 0, bad_tools
        assert res.stdout == "", bad_tools
        assert "empty or malformed" in res.stderr, bad_tools

    tools.write_text("search_tool,use_tool\n", encoding="utf-8")
    cfg.write_text("   \n", encoding="utf-8")
    ws_cfg = subprocess.run(
        [
            "bash",
            "-c",
            f"HOME={quoted_home}; source {quoted_aliases}; _CL_REPO_ROOT={quoted_root}; CL_DRY_RUN=1 grok-brain hi",
        ],
        capture_output=True,
        text=True,
    )
    assert ws_cfg.returncode != 0
    assert ws_cfg.stdout == ""
    assert "missing or empty" in ws_cfg.stderr

    dir_root = tmp_path / "dir-case"
    dir_profile = dir_root / "harnesses" / "cognitive-lead-grok" / "brain-profile"
    (dir_profile / ".grok" / "config.toml").mkdir(parents=True)
    (dir_profile / "disallowed-tools.txt").write_text(
        "search_tool,use_tool\n", encoding="utf-8"
    )
    quoted_dir_root = shlex.quote(str(dir_root))
    dir_cfg = subprocess.run(
        [
            "bash",
            "-c",
            f"HOME={quoted_home}; source {quoted_aliases}; _CL_REPO_ROOT={quoted_dir_root}; CL_DRY_RUN=1 grok-brain hi",
        ],
        capture_output=True,
        text=True,
    )
    assert dir_cfg.returncode != 0
    assert dir_cfg.stdout == ""
    assert "missing or empty" in dir_cfg.stderr


def test_grok_brain_profile_disables_all_template_mcp_servers():
    """Guard against drift between config.toml.template and the Grok brain-profile denylist."""
    repo_root = Path(__file__).resolve().parent.parent
    template_path = (
        repo_root / "harnesses" / "cognitive-lead-grok" / "config.toml.template"
    )
    profile_path = (
        repo_root
        / "harnesses"
        / "cognitive-lead-grok"
        / "brain-profile"
        / ".grok"
        / "config.toml"
    )
    tools_path = (
        repo_root
        / "harnesses"
        / "cognitive-lead-grok"
        / "brain-profile"
        / "disallowed-tools.txt"
    )

    template = tomllib.loads(template_path.read_text(encoding="utf-8"))
    profile = tomllib.loads(profile_path.read_text(encoding="utf-8"))

    template_servers = set(template["mcp_servers"])
    assert "browser" in template_servers
    for name in sorted(template_servers):
        assert name in profile["mcp_servers"], (
            f"missing brain-profile override for {name}"
        )
        entry = profile["mcp_servers"][name]
        assert entry["enabled"] is False, f"server {name} is not disabled"
        assert entry["url"] == "http://127.0.0.1:9/mcp", (
            f"server {name} does not point to dead port 9"
        )

    raw_tools = tools_path.read_text(encoding="utf-8").rstrip("\n")
    assert raw_tools == "".join(raw_tools.split()), (
        "disallowed-tools.txt must not contain internal whitespace"
    )
    entries = raw_tools.split(",")
    assert all(entries), "disallowed-tools.txt contains an empty entry"
    assert "search_tool" in entries
    assert "use_tool" in entries
    assert "CallMcpTool" in entries
    assert "GetMcpTools" in entries
    assert "run_terminal_cmd" in entries
    dead_ids = (
        "get_command_or_subagent_output",
        "wait_commands_or_subagents",
        "scheduler_create",
        "scheduler_delete",
        "scheduler_list",
        "monitor",
        "workflow",
        "enter_plan_mode",
    )
    for dead_id in dead_ids:
        assert dead_id not in entries
    assert "Shell" in entries
    assert "Execute" in entries
    assert len(entries) == 23
    assert len(entries) == len(set(entries))


def test_grok_docs_web_shell_and_zed_acp_match_live_contract():
    """Stale Grok launch and Brain ACP docs must match the live 2.0.31 contract."""
    repo_root = Path(__file__).resolve().parent.parent
    web_shell = (repo_root / "docs" / "web-shell.md").read_text(encoding="utf-8")
    web_shell_plain = " ".join(web_shell.replace("`", "").split())
    assert "agy also injects --dangerously-skip-permissions" not in web_shell_plain
    assert "grok and grok agent inject --agent cognitive-executor" not in web_shell_plain
    assert "AGY_SKIP_PERMISSIONS=1" in web_shell_plain
    assert "without --agent" in web_shell_plain
    assert "agent-host" in web_shell_plain
    assert "leader" in web_shell_plain

    grok_doc = (repo_root / "docs" / "grok.md").read_text(encoding="utf-8")
    assert "if [ ! -f ~/.grok/config.toml ]" in grok_doc
    assert "cognitive-brain.md" in grok_doc
    assert "browser__browser_run_code_unsafe" in grok_doc
    assert "memory__delete_memory" in grok_doc
    assert "2.0.31" in grok_doc
    assert "grok 1.0.116" not in grok_doc

    zed_doc = (repo_root / "docs" / "zed-acp.md").read_text(encoding="utf-8")
    grok_rows = [line for line in zed_doc.splitlines() if line.startswith("| Grok Build")]
    assert grok_rows, "docs/zed-acp.md is missing the Grok Build row"
    assert all("1.0.116" not in row for row in grok_rows)
    assert "2.0.31" in zed_doc

    readme = (repo_root / "harnesses" / "cognitive-lead-grok" / "README.md").read_text(
        encoding="utf-8"
    )
    assert "2.0.31" in readme
    assert "2.0.15" not in readme

    llm = (repo_root / "LLM.txt").read_text(encoding="utf-8")
    grok_check = [
        line
        for line in llm.splitlines()
        if line.startswith("- Grok must hold")
    ]
    assert grok_check, "LLM.txt is missing the Grok U5 checklist line"
    assert "browser__browser_run_code_unsafe" in grok_check[0]
    assert "memory__delete_memory" in grok_check[0]


def test_grok_brain_launcher_exports_cursor_compat_disables(tmp_path):
    """Verify grok-brain passes all four plural GROK_CURSOR_*_ENABLED=0 env vars to grok."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    stub = bin_dir / "grok"
    stub.write_text(
        "#!/usr/bin/env bash\nset -euo pipefail\nenv | grep '^GROK_CURSOR_' | sort\n",
        encoding="utf-8",
    )
    stub.chmod(0o755)
    quoted_aliases = shlex.quote(str(ALIASES))
    quoted_bin = shlex.quote(str(bin_dir))
    empty_home = tmp_path / "empty-home"
    empty_home.mkdir()
    quoted_home = shlex.quote(str(empty_home))
    res = subprocess.run(
        [
            "bash",
            "-c",
            f"HOME={quoted_home}; PATH={quoted_bin}:$PATH; source {quoted_aliases}; grok-brain hi",
        ],
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0, res.stderr
    assert res.stdout.splitlines() == [
        "GROK_CURSOR_AGENTS_ENABLED=0",
        "GROK_CURSOR_MCPS_ENABLED=0",
        "GROK_CURSOR_RULES_ENABLED=0",
        "GROK_CURSOR_SKILLS_ENABLED=0",
    ]


def test_grok_brain_launcher_prefers_global_config_dir(tmp_path):
    """Verify grok-brain prefers an installed ~/.config/grok-brain profile over the repo bundle."""
    home = tmp_path / "home"
    global_profile = home / ".config" / "grok-brain"
    (global_profile / ".grok").mkdir(parents=True)
    (global_profile / ".grok" / "config.toml").write_text(
        '[mcp_servers.browser]\nurl = "http://127.0.0.1:9/mcp"\nenabled = false\n',
        encoding="utf-8",
    )
    (global_profile / "disallowed-tools.txt").write_text(
        "search_tool,use_tool\n", encoding="utf-8"
    )
    empty_repo = tmp_path / "empty-repo"
    empty_repo.mkdir()
    quoted_aliases = shlex.quote(str(ALIASES))
    quoted_home = shlex.quote(str(home))
    quoted_repo = shlex.quote(str(empty_repo))
    res = subprocess.run(
        [
            "bash",
            "-c",
            f"HOME={quoted_home}; source {quoted_aliases}; _CL_REPO_ROOT={quoted_repo}; CL_DRY_RUN=1 grok-brain hi",
        ],
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0, res.stderr
    assert "--cwd" in res.stdout
    assert str(global_profile) in res.stdout
