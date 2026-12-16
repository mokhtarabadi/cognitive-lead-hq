"""Regression tests for the prompt-only cognitive-brain harness agents."""

import importlib.util
import json
import subprocess
import sys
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
    assert builder.GEMINI_PLUGIN / "prompts" / "system-prompt.manual.md" in gemini
    assert builder.GEMINI_PLUGIN / "settings.brain.json" in gemini

    claude = builder.expected_claude_files()
    assert builder.CLAUDE_PLUGIN / "prompts" / "system-prompt.manual.md" in claude
    assert claude[builder.CLAUDE_PLUGIN / "scripts" / "launch-brain.sh"]


def test_brain_agent_bodies_byte_identical_to_manual_prompt():
    # Task 481: brain bodies are manual prompt + viewer contract + OpenUI skill
    # via _brain_viewer_prompt_body(source_name); the manual prompt source stays untouched.
    expected = [
        (
            "agy-brain",
            builder.expected_files()[builder.PLUGIN / "agents" / "cognitive-brain.md"],
        ),
        (
            "grok-brain",
            builder.expected_grok_files()[
                builder.GROK_PLUGIN / "agents" / "cognitive-brain.md"
            ],
        ),
        (
            "oc-brain",
            builder.expected_opencode_files()[
                builder.OPENCODE_PLUGIN / "agents" / "cognitive-brain.md"
            ],
        ),
        (
            "oc-brain",
            builder.expected_opencode_files()[
                builder.OPENCODE_PLUGIN
                / "brain-profile"
                / "agents"
                / "cognitive-brain.md"
            ],
        ),
    ]
    for source_name, data in expected:
        text = data.decode("utf-8")
        assert _body_after_frontmatter(text) == builder._brain_viewer_prompt_body(
            source_name
        )
        assert f'source="{source_name}"' in text
        assert "<harness-name>" not in text
        assert "<brain_viewer_output_contract>" in text
        assert "platform layer (generated; edit the OpenCode source" not in text

    prompt_bytes = builder._manual_prompt_body().encode("utf-8")
    gemini = builder.expected_gemini_files()
    assert (
        gemini[builder.GEMINI_PLUGIN / "prompts" / "system-prompt.manual.md"]
        == prompt_bytes
    )
    assert gemini[
        builder.GEMINI_PLUGIN / "prompts" / "brain-viewer.md"
    ] == builder._brain_viewer_prompt_body("gemini-brain").encode("utf-8")
    claude = builder.expected_claude_files()
    assert (
        claude[builder.CLAUDE_PLUGIN / "prompts" / "system-prompt.manual.md"]
        == prompt_bytes
    )
    assert claude[
        builder.CLAUDE_PLUGIN / "prompts" / "brain-viewer.md"
    ] == builder._brain_viewer_prompt_body("claude-brain").encode("utf-8")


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
    assert "mcpServers:" in agy_text
    assert "brain-viewer" in agy_text
    assert "http://127.0.0.1:8110/mcp" in agy_text
    assert "inheritCustomizations: false" in agy_text
    assert "mainAgent: true" in agy_text

    grok_text = builder.expected_grok_files()[
        builder.GROK_PLUGIN / "agents" / "cognitive-brain.md"
    ].decode("utf-8")
    assert "promptMode: full" in grok_text
    assert "brain-viewer__render_output" in grok_text
    assert "brain-viewer__viewer_status" in grok_text
    assert "agentsMd: false" in grok_text
    assert "completionRequirement" not in grok_text

    oc_text = builder.expected_opencode_files()[
        builder.OPENCODE_PLUGIN / "agents" / "cognitive-brain.md"
    ].decode("utf-8")
    assert "mode: primary" in oc_text
    assert "effect: deny" in oc_text
    assert "brain_viewer_*" in oc_text

    profile = json.loads(builder.OPENCODE_BRAIN_CONFIG_JSON)
    assert profile["default_agent"] == "cognitive-brain"
    assert profile["mcp"]["brain-viewer"]["url"] == "http://127.0.0.1:8110/mcp"

    settings = json.loads(builder.GEMINI_BRAIN_SETTINGS_JSON)
    assert settings["tools"]["core"] == []
    assert (
        settings["mcpServers"]["brain-viewer"]["httpUrl"] == "http://127.0.0.1:8110/mcp"
    )
    assert settings["context"]["fileName"] == ["__cognitive_brain_no_context__.md"]
    assert settings["context"]["memoryBoundaryMarkers"] == []

    launch = builder.CLAUDE_LAUNCH_BRAIN_SH
    assert "--system-prompt-file" in launch
    assert "prompts/brain-viewer.md" in launch
    assert '--tools ""' in launch
    assert '--allowedTools "mcp__brain-viewer__*"' in launch
    assert "--strict-mcp-config" in launch
    assert '"brain-viewer":{"type":"http","url":"http://127.0.0.1:8110/mcp"}' in launch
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
    poisoned = tmp_path / "system-prompt.manual.md"
    poisoned.write_text("prompt with ${{ delimiter\n", encoding="utf-8")
    monkeypatch.setattr(builder, "MANUAL_PROMPT", poisoned)
    with pytest.raises(SystemExit):
        builder._manual_prompt_body()


def test_manual_prompt_body_rejects_gemini_substitution_token(tmp_path, monkeypatch):
    poisoned = tmp_path / "system-prompt.manual.md"
    poisoned.write_text("prompt with ${AgentSkills} token\n", encoding="utf-8")
    monkeypatch.setattr(builder, "MANUAL_PROMPT", poisoned)
    with pytest.raises(SystemExit):
        builder._manual_prompt_body()


def test_manual_prompt_body_rejects_unresolved_mode_tag(tmp_path, monkeypatch):
    poisoned = tmp_path / "system-prompt.manual.md"
    poisoned.write_text("<!--MODE:manual--> leftover\n", encoding="utf-8")
    monkeypatch.setattr(builder, "MANUAL_PROMPT", poisoned)
    with pytest.raises(SystemExit):
        builder._manual_prompt_body()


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


def test_headless_external_brain_turn_contract_is_in_executor_and_harnesses():
    """The headless manual-mode brain turn is documented once and copied everywhere.

    Manual mode stays on the external CLI. Automatic mode keeps the existing
    bridge. The agy permission exception stays on the headless command only.
    """
    required = (
        "Headless External Brain Turns (Manual Mode CLI Path)",
        "command agy",
        "--agent cognitive-brain",
        "--input-format stream-json",
        "--output-format stream-json",
        "--disable-slash-commands",
        "--conversation",
        '--conversation="$CONVERSATION_ID"',
        '{"event": "user", "message": {"content":',
        "128 KB",
        "render_output",
        'source="agy-brain"',
        "final=true",
        "--dangerously-skip-permissions",
        "Never edit global `settings.json`",
        "agy-brain",
        "grok-brain",
        "oc-brain",
        "gemini-brain",
        "claude-brain",
        "escaped source",
    )
    copies = _executor_copies()
    # Source executor + 5 harness agents + 3 harness executor skills = 9 copies.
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
        # The contract phrases must survive frontmatter and tool-mapping banners.
        for phrase in required:
            assert phrase in text, f"{path.relative_to(ROOT)} missing {phrase!r}"


def test_prompt_only_brain_launchers_do_not_carry_the_headless_permission_flag():
    """Interactive brain launchers and configs stay free of auto-approve flags.

    The Hands agy() wrapper adds --dangerously-skip-permissions unconditionally
    on non-subcommands and injects --agent cognitive-executor only when --agent
    is absent, which is why headless Brain turns invoke `command agy` directly.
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

    # Hands agy() injects --dangerously-skip-permissions on non-subcommands and
    # gates only --agent cognitive-executor on _cl_has_flag "--agent".
    agy_fn = text.split("agy()", 1)[1].split("\nagent()", 1)[0]
    assert '_cl_has_flag "--agent"' in agy_fn
    assert "--agent cognitive-executor" in agy_fn
    assert "--dangerously-skip-permissions" in agy_fn

    # Dry-run proves why headless turns use `command agy` instead of the agy() wrapper.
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
    assert "--dangerously-skip-permissions" in wrapper_line
    assert "--agent cognitive-executor" not in wrapper_line
    assert "--dangerously-skip-permissions" not in brain_line
    assert "agy --agent cognitive-brain --input-format stream-json" == brain_line
