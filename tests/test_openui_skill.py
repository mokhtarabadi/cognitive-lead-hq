# Sibling Docs: tests/README.md | Decisions: tests/DECISIONS.md
"""Regression tests for the vendored openui skill and Prompt Composer OpenUI Lang previewer."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILL_MD = REPO / "skill-templates" / "openui" / "SKILL.md"
FRAGMENT_07 = REPO / "prompts" / "fragments" / "07-agent_skills_registry.md"
EXECUTOR_MD = REPO / "agents" / "cognitive-executor.md"
PREVIEW_JS = REPO / "tools" / "prompt-composer" / "openui-preview.js"
COMPOSER_HTML = REPO / "tools" / "prompt-composer" / "index.html"


def test_openui_skill_file_and_registry_sync():
    """skill-templates/openui/SKILL.md must stay under Antigravity's 23 KB limit and be registered everywhere."""
    assert SKILL_MD.is_file(), "skill-templates/openui/SKILL.md missing"
    raw = SKILL_MD.read_bytes()
    assert len(raw) < 23000, f"openui/SKILL.md exceeds 23 KB limit: {len(raw)} bytes"
    text = raw.decode("utf-8")
    assert text.startswith("---\nname: openui\n")
    for token in (
        "openuiLibrary",
        "openuiChatLibrary",
        "defineComponent",
        "createLibrary",
        "generateSystemPrompt",
        "@openuidev/react-lang",
        "@openuidev/react-ui",
        "@openuidev/vue-lang",
        "@openuidev/svelte-lang",
        "@openuidev/angular-lang",
        "com.openui:openui-compose",
        "@openuidev/channels",
        "openui-server",
        "https://api.thesys.dev/v1/autofix",
        "Table([Col(",
        "BarChart(",
    ):
        assert token in text, f"openui/SKILL.md missing core reference: {token}"
    assert "Visual Composition Playbook" in text
    assert "HQ Chat Boundary" in text

    assert "- **openui**:" in FRAGMENT_07.read_text(encoding="utf-8")
    assert "`openui`" in EXECUTOR_MD.read_text(encoding="utf-8")
    assert "`openui`" in (REPO / "README.md").read_text(encoding="utf-8")


def test_openui_preview_js_parser_and_xss_safe_renderer():
    """tools/prompt-composer/openui-preview.js must parse OpenUI Lang 1.0 and render escaped HTML with zero CDN."""
    assert PREVIEW_JS.is_file(), "tools/prompt-composer/openui-preview.js missing"
    check = subprocess.run(
        ["node", "--check", str(PREVIEW_JS)], capture_output=True, text=True
    )
    assert check.returncode == 0, check.stderr

    probe_code = """
    const mod = require('./tools/prompt-composer/openui-preview.js');
    const sample = [
      '```openui-lang',
      'root = Stack([hdr, kpi, tbl, chart, callout, steps, btns])',
      'hdr = CardHeader("Q3 Revenue <script>alert(1)</script>", "Up 18% YoY")',
      'kpi = KeyValue([{label: "Net ARR", value: "$4.2M"}, {label: "Growth", value: "+18%"}])',
      'tbl = Table([Col("Region", ["NA", "EU", "APAC"]), Col("Revenue ($K)", [420, 310, 180], "number")])',
      'chart = BarChart(["NA", "EU", "APAC"], [Series("Q3", [420, 310, 180])])',
      'callout = Callout("info", "Target Met", "All regions exceeded forecast.")',
      'steps = Steps([{title: "Ingest", status: "done"}, {title: "Verify", status: "current"}])',
      'btns = Buttons([Button("Export Report", @ToAssistant("Export Q3"), "primary")])',
      '```'
    ].join('\\n');
    const parsed = mod.parseOpenUILang(sample);
    const html = mod.renderOpenUIHtml(sample);
    console.log(JSON.stringify({
      rootType: parsed.root ? parsed.root.typeName : null,
      stmtCount: parsed.statementCount,
      errors: parsed.errors,
      html
    }));
    """
    run = subprocess.run(
        ["node", "-e", probe_code],
        capture_output=True,
        text=True,
        cwd=str(REPO),
    )
    assert run.returncode == 0, run.stderr
    data = json.loads(run.stdout)
    assert data["rootType"] == "Stack"
    assert data["stmtCount"] == 8
    assert data["errors"] == []
    html = data["html"]
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html
    assert "Q3 Revenue" in html
    assert "420" in html
    assert "Export Report" in html

    composer_html = COMPOSER_HTML.read_text(encoding="utf-8")
    assert "openui-preview.js" in composer_html
    assert "openui-input" in composer_html
    assert "openui-render-output" in composer_html
    assert (
        "https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css"
        in composer_html
    )
    assert (
        'integrity="sha384-QWTKZyjpPEjISv5WaRU9OFeRpok6YctnYmDr5pNlyT2bRjXh0JMhjY6hW+ALEwIH"'
        in composer_html
    )
    assert "https://fonts.googleapis.com/css2?" in composer_html
    assert "Vazirmatn" in composer_html
    assert "display=swap" in composer_html
    assert "vendor/bootstrap.min.css" not in composer_html
    assert (
        "https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"
        in composer_html
    )
    assert "vendor/bootstrap.bundle.min.js" not in composer_html
    assert not (COMPOSER_HTML.parent / "vendor" / "bootstrap.min.css").exists()
    assert not (COMPOSER_HTML.parent / "vendor" / "fonts").exists()
    assert (
        "sha384-YvpcrYf0tY3lHB60NNkmXc5s9fDVZLESaAA55NDzOxhy9GkcIdslK1eN7N6jIeHz"
        in composer_html
    )


def test_openui_preview_js_handles_empty_malformed_and_non_numeric_inputs():
    """Empty input, malformed lines, and non-numeric chart values must fail safely without NaN."""
    probe_code = """
    const mod = require('./tools/prompt-composer/openui-preview.js');
    const emptyHtml = mod.renderOpenUIHtml('');
    const badParse = mod.parseOpenUILang('not an assignment line');
    const nanChart = mod.renderOpenUIHtml(
      'root = BarChart(["A"], [Series("S", ["N/A"])])'
    );
    console.log(JSON.stringify({ emptyHtml, badParse, nanChart }));
    """
    run = subprocess.run(
        ["node", "-e", probe_code],
        capture_output=True,
        text=True,
        cwd=str(REPO),
    )
    assert run.returncode == 0, run.stderr
    data = json.loads(run.stdout)
    assert "openui-callout-warning" in data["emptyHtml"]
    assert any(e["code"] == "parse-failed" for e in data["badParse"]["errors"])
    assert "NaN" not in data["nanChart"]


def test_openui_barchart_data_pct_and_composer_theme_binding():
    """Verify BarChart emits data-pct and Prompt Composer binds theme toggle via addEventListener."""
    probe_code = """
    const mod = require('./tools/prompt-composer/openui-preview.js');
    const html = mod.renderOpenUIHtml('root = BarChart(["A", "B"], [Series("S", [25, 50])])');
    console.log(html);
    """
    run = subprocess.run(
        ["node", "-e", probe_code],
        capture_output=True,
        text=True,
        cwd=str(REPO),
    )
    assert run.returncode == 0, run.stderr
    assert 'data-pct="50"' in run.stdout
    assert 'data-pct="100"' in run.stdout

    composer_html = COMPOSER_HTML.read_text(encoding="utf-8")
    assert 'onclick="toggleComposerTheme()"' not in composer_html
    assert (
        "getElementById('composer-theme-btn')" in composer_html
        or 'getElementById("composer-theme-btn")' in composer_html
    )
