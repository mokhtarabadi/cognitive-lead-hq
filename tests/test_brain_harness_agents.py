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
