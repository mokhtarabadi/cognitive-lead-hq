# Sibling Docs: tests/README.md | Decisions: tests/DECISIONS.md
"""Unit tests for the brain_turn request preflight (GitHub issue 18).

Offline only: the preflight validator is pure (stdlib, no network), and
the brain_turn wiring tests prove preflight still runs before the
manual/relay mode lock.
"""

import sys
from pathlib import Path

import pytest

BRIDGE_DIR = Path(__file__).parent.parent / "mcp-brain-bridge"
sys.path.insert(0, str(BRIDGE_DIR))

import preflight
import server as bridge


def _mk_project(tmp_path, name="proj"):
    proj = tmp_path / name
    (proj / "tasks" / "backlog").mkdir(parents=True)
    return proj


def _clean_env(monkeypatch):
    for key in ("BRAIN_PROJECT_ROOT", "BRAIN_WORKSPACE_ROOT", "OPENCODE_SESSION_ID"):
        monkeypatch.delenv(key, raising=False)


# --- resolve_project_root: explicit root is strict ---


def test_explicit_root_with_tasks_resolves(tmp_path):
    proj = _mk_project(tmp_path)
    assert preflight.resolve_project_root(str(proj)) == proj.resolve()


def test_explicit_root_without_tasks_raises(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)  # cwd HAS no tasks; must not matter
    bare = tmp_path / "bare"
    bare.mkdir()
    with pytest.raises(preflight.PreflightError, match="project_root"):
        preflight.resolve_project_root(str(bare))


def test_explicit_root_missing_raises(tmp_path):
    with pytest.raises(preflight.PreflightError, match="project_root"):
        preflight.resolve_project_root(str(tmp_path / "nope"))


def test_explicit_root_file_not_dir_raises(tmp_path):
    f = tmp_path / "f.txt"
    f.write_text("x", encoding="utf-8")
    with pytest.raises(preflight.PreflightError, match="project_root"):
        preflight.resolve_project_root(str(f))


# --- resolve_project_root: omitted root resolves via chain ---


def test_env_project_root_used_when_omitted(tmp_path, monkeypatch):
    proj = _mk_project(tmp_path)
    bare = tmp_path / "bare"
    bare.mkdir()
    monkeypatch.chdir(bare)
    monkeypatch.setenv("BRAIN_PROJECT_ROOT", str(proj))
    assert preflight.resolve_project_root(None) == proj.resolve()


def test_env_root_without_tasks_falls_through_to_walkup(tmp_path, monkeypatch):
    proj = _mk_project(tmp_path)
    sub = proj / "sub"
    sub.mkdir()
    monkeypatch.chdir(sub)
    monkeypatch.setenv("BRAIN_PROJECT_ROOT", str(tmp_path / "bare"))
    (tmp_path / "bare").mkdir()
    assert preflight.resolve_project_root(None) == proj.resolve()


def test_walkup_finds_parent_tasks(tmp_path, monkeypatch):
    proj = _mk_project(tmp_path)
    deep = proj / "a" / "b"
    deep.mkdir(parents=True)
    monkeypatch.chdir(deep)
    _clean_env(monkeypatch)
    assert preflight.resolve_project_root(None) == proj.resolve()


def test_nothing_resolves_raises_with_remedy(tmp_path, monkeypatch):
    bare = tmp_path / "bare"
    bare.mkdir()
    monkeypatch.chdir(bare)
    _clean_env(monkeypatch)
    with pytest.raises(preflight.PreflightError, match="project_root"):
        preflight.resolve_project_root(None)


# --- task / session binding ---


def test_task_id_bare_digits_ok(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENCODE_SESSION_ID", raising=False)
    proj = _mk_project(tmp_path)
    req = preflight.validate_request(task_id="257", project_root=str(proj))
    assert req.binding == "task"
    assert req.task_id == "257"
    assert req.session_id is None


def test_task_id_suffix_rejected(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENCODE_SESSION_ID", raising=False)
    proj = _mk_project(tmp_path)
    with pytest.raises(preflight.PreflightError, match="task_id"):
        preflight.validate_request(task_id="215qa", project_root=str(proj))


def test_session_id_ok(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENCODE_SESSION_ID", raising=False)
    proj = _mk_project(tmp_path)
    req = preflight.validate_request(session_id="cando-828", project_root=str(proj))
    assert req.binding == "session"
    assert req.session_id == "cando-828"


def test_session_id_bad_chars_rejected(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENCODE_SESSION_ID", raising=False)
    proj = _mk_project(tmp_path)
    with pytest.raises(preflight.PreflightError, match="session_id"):
        preflight.validate_request(session_id="a/b", project_root=str(proj))


def test_both_ids_coexist_session_first(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENCODE_SESSION_ID", raising=False)
    proj = _mk_project(tmp_path)
    req = preflight.validate_request(
        task_id="257", session_id="s", project_root=str(proj)
    )
    assert req.binding == "session"
    assert req.task_id == "257"
    assert req.session_id == "s"
    assert req.history_key == "s"


def test_session_only_binds_session(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENCODE_SESSION_ID", raising=False)
    proj = _mk_project(tmp_path)
    req = preflight.validate_request(session_id="s", project_root=str(proj))
    assert req.binding == "session"
    assert req.history_key == "s"


def test_preflight_uses_ambient_opencode_session_id(tmp_path, monkeypatch):
    proj = _mk_project(tmp_path)
    monkeypatch.setenv("OPENCODE_SESSION_ID", "ses_test123")
    req = preflight.validate_request(project_root=str(proj))
    assert req.binding == "session"
    assert req.session_id == "ses_test123"
    assert req.history_key == "ses_test123"


def test_neither_id_is_oneoff_without_root(tmp_path, monkeypatch):
    bare = tmp_path / "bare"
    bare.mkdir()
    monkeypatch.chdir(bare)
    _clean_env(monkeypatch)
    req = preflight.validate_request()
    assert req.binding == "one-off"
    assert req.project_root is None


# --- stage / flags / kanban / required_tools ---


def test_stage_allowlist_ok(tmp_path):
    proj = _mk_project(tmp_path)
    req = preflight.validate_request(task_id="1", project_root=str(proj), stage="qa")
    assert req.stage == "qa"


def test_stage_unknown_rejected(tmp_path):
    proj = _mk_project(tmp_path)
    with pytest.raises(preflight.PreflightError, match="stage"):
        preflight.validate_request(task_id="1", project_root=str(proj), stage="bogus")


def test_flags_must_be_bool(tmp_path):
    proj = _mk_project(tmp_path)
    with pytest.raises(preflight.PreflightError, match="include_bundle"):
        preflight.validate_request(
            task_id="1", project_root=str(proj), include_bundle="yes"
        )
    with pytest.raises(preflight.PreflightError, match="include_diff"):
        preflight.validate_request(task_id="1", project_root=str(proj), include_diff=1)


def test_kanban_path_under_tasks_ok(tmp_path):
    proj = _mk_project(tmp_path)
    req = preflight.validate_request(
        task_id="1", project_root=str(proj), kanban_path="tasks/qa/257-x.md"
    )
    assert req.kanban_path == (proj.resolve() / "tasks" / "qa" / "257-x.md")


def test_kanban_path_escape_rejected(tmp_path):
    proj = _mk_project(tmp_path)
    with pytest.raises(preflight.PreflightError, match="kanban_path"):
        preflight.validate_request(
            task_id="1", project_root=str(proj), kanban_path="../outside.md"
        )
    with pytest.raises(preflight.PreflightError, match="kanban_path"):
        preflight.validate_request(
            task_id="1", project_root=str(proj), kanban_path="/etc/passwd"
        )


def test_required_tools_typechecked(tmp_path):
    proj = _mk_project(tmp_path)
    req = preflight.validate_request(
        task_id="1", project_root=str(proj), required_tools=["question"]
    )
    assert req.required_tools == ("question",)
    with pytest.raises(preflight.PreflightError, match="required_tools"):
        preflight.validate_request(
            task_id="1", project_root=str(proj), required_tools="question"
        )
    with pytest.raises(preflight.PreflightError, match="required_tools"):
        preflight.validate_request(
            task_id="1", project_root=str(proj), required_tools=[123]
        )


# --- brain_turn wiring: preflight runs before the mode lock ---


def _brain_turn():
    call = bridge.brain_turn
    return call.fn if hasattr(call, "fn") else call


def test_brain_turn_bad_explicit_root_raises_before_transport(tmp_path, monkeypatch):
    monkeypatch.delenv("COGNITIVE_MODE", raising=False)
    with pytest.raises(preflight.PreflightError):
        _brain_turn()("q", task_id="257", project_root=str(tmp_path / "bare-no-tasks"))


def test_brain_turn_task_and_session_coexist_under_session(tmp_path, monkeypatch):
    proj = _mk_project(tmp_path)
    monkeypatch.delenv("COGNITIVE_MODE", raising=False)
    result = _brain_turn()("q", task_id="257", session_id="s", project_root=str(proj))
    assert result["status"] == "REPORT"
    assert result["diagnostics"]["code"] == "MODE_LOCKED_MANUAL"
    assert result["mode"] == "manual"
    assert result["xml_blocks"] == []


def test_brain_turn_legacy_shape_still_works(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENCODE_SESSION_ID", raising=False)
    monkeypatch.delenv("COGNITIVE_MODE", raising=False)
    proj = _mk_project(tmp_path)
    result = _brain_turn()("q", task_id="257", project_root=str(proj))
    assert result["status"] == "REPORT"
    assert result["diagnostics"]["code"] == "MODE_LOCKED_MANUAL"
    assert result["model"] == "manual-locked"


def test_resolve_cognitive_mode_env_manual_overrides_automatic_config(
    tmp_path, monkeypatch
):
    """An explicit manual env var beats an automatic config file."""
    proj = _mk_project(tmp_path)
    cfg = proj / ".opencode"
    cfg.mkdir(parents=True)
    (cfg / "cognitive-mode.json").write_text('{"mode": "automatic"}', encoding="utf-8")
    monkeypatch.setenv("COGNITIVE_MODE", "manual")
    assert preflight.resolve_cognitive_mode(proj) == ("manual", "env:COGNITIVE_MODE")


def test_resolve_cognitive_mode_env_automatic_overrides_manual_config(
    tmp_path, monkeypatch
):
    """Legacy automatic fails closed to manual even when config says manual."""
    proj = _mk_project(tmp_path)
    cfg = proj / ".opencode"
    cfg.mkdir(parents=True)
    (cfg / "cognitive-mode.json").write_text('{"mode": "manual"}', encoding="utf-8")
    monkeypatch.setenv("COGNITIVE_MODE", "automatic")
    assert preflight.resolve_cognitive_mode(proj) == (
        "manual",
        "deprecated:automatic->manual",
    )


def test_resolve_cognitive_mode_blank_env_falls_through_to_config(
    tmp_path, monkeypatch
):
    """A blank env value means unset, so the config file decides."""
    proj = _mk_project(tmp_path)
    cfg = proj / ".opencode"
    cfg.mkdir(parents=True)
    (cfg / "cognitive-mode.json").write_text('{"mode": "manual"}', encoding="utf-8")
    monkeypatch.setenv("COGNITIVE_MODE", "")
    assert preflight.resolve_cognitive_mode(proj) == (
        "manual",
        "config:.opencode/cognitive-mode.json",
    )


def test_resolve_cognitive_mode_invalid_env_fails_safe_to_manual(tmp_path, monkeypatch):
    """An unrecognized env value never unlocks the bridge."""
    proj = _mk_project(tmp_path)
    monkeypatch.setenv("COGNITIVE_MODE", "bogus")
    assert preflight.resolve_cognitive_mode(proj) == (
        "manual",
        "fallback:invalid-env:bogus",
    )


def test_resolve_cognitive_mode_malformed_config_fails_safe_to_manual(
    tmp_path, monkeypatch
):
    """Malformed config JSON fails closed to manual, never automatic."""
    proj = _mk_project(tmp_path)
    cfg = proj / ".opencode"
    cfg.mkdir(parents=True)
    (cfg / "cognitive-mode.json").write_text("{not json", encoding="utf-8")
    monkeypatch.delenv("COGNITIVE_MODE", raising=False)
    assert preflight.resolve_cognitive_mode(proj) == (
        "manual",
        "fallback:invalid-config",
    )


def test_resolve_cognitive_mode_missing_file_and_unset_env_is_unset(
    tmp_path, monkeypatch
):
    """No config and no env defaults to manual instead of an unset provider path."""
    proj = _mk_project(tmp_path)
    monkeypatch.delenv("COGNITIVE_MODE", raising=False)
    assert preflight.resolve_cognitive_mode(proj) == ("manual", "default:manual")


def test_resolve_cognitive_mode_relay_config_and_env(tmp_path, monkeypatch):
    """Relay is a first-class mode, while invalid inputs still fail closed."""
    proj = _mk_project(tmp_path)
    cfg = proj / ".opencode"
    cfg.mkdir(parents=True)
    (cfg / "cognitive-mode.json").write_text('{"mode": "relay"}', encoding="utf-8")
    monkeypatch.delenv("COGNITIVE_MODE", raising=False)
    assert preflight.resolve_cognitive_mode(proj) == (
        "relay",
        "config:.opencode/cognitive-mode.json",
    )

    (cfg / "cognitive-mode.json").write_text('{"mode": "manual"}', encoding="utf-8")
    monkeypatch.setenv("COGNITIVE_MODE", "relay")
    assert preflight.resolve_cognitive_mode(proj) == ("relay", "env:COGNITIVE_MODE")

    (cfg / "cognitive-mode.json").write_text('{"mode": "relay"}', encoding="utf-8")
    monkeypatch.setenv("COGNITIVE_MODE", "manual")
    assert preflight.resolve_cognitive_mode(proj) == ("manual", "env:COGNITIVE_MODE")

    monkeypatch.setenv("COGNITIVE_MODE", "bogus")
    assert preflight.resolve_cognitive_mode(proj) == (
        "manual",
        "fallback:invalid-env:bogus",
    )

    monkeypatch.delenv("COGNITIVE_MODE", raising=False)
    (cfg / "cognitive-mode.json").write_text("{not json", encoding="utf-8")
    assert preflight.resolve_cognitive_mode(proj) == (
        "manual",
        "fallback:invalid-config",
    )


def test_cognitive_mode_retires_automatic_and_defaults_to_manual(tmp_path, monkeypatch):
    """Retired automatic mode fails closed, and an unset switch defaults to manual."""
    # Happy: the supported modes are only manual and relay, from env or config.
    assert preflight.COGNITIVE_MODES == ("manual", "relay")
    proj = _mk_project(tmp_path)
    cfg = proj / ".opencode"
    cfg.mkdir(parents=True)
    (cfg / "cognitive-mode.json").write_text('{"mode": "manual"}', encoding="utf-8")
    monkeypatch.delenv("COGNITIVE_MODE", raising=False)
    assert preflight.resolve_cognitive_mode(proj) == (
        "manual",
        "config:.opencode/cognitive-mode.json",
    )
    (cfg / "cognitive-mode.json").write_text('{"mode": "relay"}', encoding="utf-8")
    assert preflight.resolve_cognitive_mode(proj) == (
        "relay",
        "config:.opencode/cognitive-mode.json",
    )
    monkeypatch.setenv("COGNITIVE_MODE", "manual")
    assert preflight.resolve_cognitive_mode(proj) == ("manual", "env:COGNITIVE_MODE")
    monkeypatch.setenv("COGNITIVE_MODE", "relay")
    assert preflight.resolve_cognitive_mode(proj) == ("relay", "env:COGNITIVE_MODE")

    # Boundary: legacy automatic and a missing switch never reopen a provider path.
    monkeypatch.setenv("COGNITIVE_MODE", "automatic")
    assert preflight.resolve_cognitive_mode(proj) == (
        "manual",
        "deprecated:automatic->manual",
    )
    monkeypatch.delenv("COGNITIVE_MODE", raising=False)
    (cfg / "cognitive-mode.json").write_text('{"mode": "automatic"}', encoding="utf-8")
    assert preflight.resolve_cognitive_mode(proj) == (
        "manual",
        "deprecated:automatic->manual",
    )
    bare = _mk_project(tmp_path, "bare-mode")
    assert preflight.resolve_cognitive_mode(bare) == ("manual", "default:manual")
    assert preflight.resolve_cognitive_mode(None) == ("manual", "default:manual")

    # Negative: invalid env and malformed JSON still fail closed to manual.
    monkeypatch.setenv("COGNITIVE_MODE", "bogus")
    assert preflight.resolve_cognitive_mode(proj) == (
        "manual",
        "fallback:invalid-env:bogus",
    )
    monkeypatch.delenv("COGNITIVE_MODE", raising=False)
    (cfg / "cognitive-mode.json").write_text("{not json", encoding="utf-8")
    assert preflight.resolve_cognitive_mode(proj) == (
        "manual",
        "fallback:invalid-config",
    )
