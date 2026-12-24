"""Unit tests for yt-channel-cloner."""

from __future__ import annotations

import json
from pathlib import Path
import sys

import pytest

# Support running pytest before editable install if needed.
SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from yt_cloner.cli import main  # noqa: E402
from yt_cloner.fetcher import fetch_channel, normalize_channel_url  # noqa: E402
from yt_cloner.prompts import (  # noqa: E402
    default_prompts_dir,
    default_templates_dir,
    discover_prompts,
    get_prompt,
    parse_frontmatter,
    render_prompt,
    validate_prompts,
)
from yt_cloner.report import (  # noqa: E402
    markdown_to_html_basic,
    render_handbook_html,
    tag_evidence_html,
)


def _write_sample_prompts(target_dir: Path) -> Path:
    target_dir.mkdir(parents=True, exist_ok=True)
    p1 = target_dir / "phase-01-strategy.md"
    p1.write_text(
        """---
phase: 1
title: "Strategy and Positioning"
slug: strategy-and-positioning
depends_on: []
outputs:
  - strategy-brief.md
---
# Phase 1: Strategy

Analyze {{CHANNEL_NAME}} ({{CHANNEL_LINK}}) for {{YOUR_NICHE}}.
- [ ] Verify top 10 videos [FACT]
""",
        encoding="utf-8",
    )
    p2 = target_dir / "phase-02-idea-engine.md"
    p2.write_text(
        """---
phase: 2
title: "Idea Engine"
slug: idea-engine
depends_on: [1]
outputs: [idea-bank.md]
---
# Phase 2: Idea Engine

Build ideas modeled on {{CHANNEL_NAME}} ({{CHANNEL_LINK}}) tailored to {{YOUR_NICHE}}.
""",
        encoding="utf-8",
    )
    return target_dir


def test_parse_frontmatter_scalars_and_lists() -> None:
    text = """---
phase: 3
title: "Packaging: Titles & Thumbnails"
slug: packaging-titles-thumbnails
enabled: true
score: 4.5
empty_val: null
depends_on: [1, 2]
outputs:
  - title-formulas.md
  - thumbnail-rules.md
---
Body line here.
"""
    fm, body = parse_frontmatter(text)
    assert fm["phase"] == 3
    assert fm["title"] == "Packaging: Titles & Thumbnails"
    assert fm["enabled"] is True
    assert fm["score"] == 4.5
    assert fm["empty_val"] is None
    assert fm["depends_on"] == [1, 2]
    assert fm["outputs"] == ["title-formulas.md", "thumbnail-rules.md"]
    assert body.strip() == "Body line here."


def test_parse_frontmatter_absent() -> None:
    raw = "# Heading only\n\nNo frontmatter."
    fm, body = parse_frontmatter(raw)
    assert fm == {}
    assert body == raw


def test_discover_get_and_render_prompt(tmp_path: Path) -> None:
    pdir = _write_sample_prompts(tmp_path / "prompts")
    prompts = discover_prompts(pdir)
    assert [p.phase for p in prompts] == [1, 2]

    p1 = get_prompt(1, pdir)
    assert p1.slug == "strategy-and-positioning"
    assert get_prompt("idea-engine", pdir).phase == 2

    rendered = render_prompt(
        p1,
        channel_name="Veritasium",
        channel_link="https://www.youtube.com/@veritasium",
        your_niche="science explainers",
        handoff_notes="Prior insight: lead with a paradox.",
    )
    assert "Veritasium" in rendered
    assert "https://www.youtube.com/@veritasium" in rendered
    assert "science explainers" in rendered
    assert "{{CHANNEL_NAME}}" not in rendered
    assert "Previous Phase Handoff Notes" in rendered
    assert "Prior insight: lead with a paradox." in rendered
    assert not rendered.startswith("---")


def test_validate_prompts_reports_errors(tmp_path: Path) -> None:
    pdir = _write_sample_prompts(tmp_path / "prompts")
    assert validate_prompts(pdir) == []

    bad = pdir / "phase-03-bad.md"
    bad.write_text("---\nphase: 2\n---\nMissing placeholders.\n", encoding="utf-8")
    errors = validate_prompts(pdir)
    assert any("duplicate phase number 2" in e for e in errors)
    assert any("missing placeholder {{CHANNEL_NAME}}" in e for e in errors)
    assert any("missing frontmatter key 'title'" in e for e in errors)


def test_normalize_channel_url() -> None:
    assert (
        normalize_channel_url("@veritasium")
        == "https://www.youtube.com/@veritasium/videos"
    )
    assert (
        normalize_channel_url("https://www.youtube.com/@MrBeast")
        == "https://www.youtube.com/@MrBeast/videos"
    )
    assert (
        normalize_channel_url("https://www.youtube.com/channel/UCX6OQ3DkcsbYNE6H8uQQuVA/videos")
        == "https://www.youtube.com/channel/UCX6OQ3DkcsbYNE6H8uQQuVA/videos"
    )
    with pytest.raises(ValueError):
        normalize_channel_url("https://example.com/not-youtube")


def test_fetch_channel_missing_ytdlp_message(monkeypatch: pytest.MonkeyPatch) -> None:
    real_import = __import__

    def fake_import(name, *args, **kwargs):
        if name == "yt_dlp":
            raise ImportError("No module named 'yt_dlp'")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr("builtins.__import__", fake_import)
    with pytest.raises(RuntimeError, match="yt-dlp is not installed"):
        fetch_channel("@veritasium")


def test_evidence_tags_and_markdown_conversion() -> None:
    tagged = tag_evidence_html("A [FACT], B [ESTIMATE], C [CLAIM], D [OUR READ].")
    assert "badge-fact" in tagged
    assert "badge-estimate" in tagged
    assert "badge-claim" in tagged
    assert "badge-our-read" in tagged

    md = """## Summary

> In simple words: hook fast and deliver honestly.

| Metric | Value | Tag |
| --- | --- | --- |
| Views | 10M | [FACT] |

- [x] Confirm title
- [ ] Draft script
"""
    html_out = markdown_to_html_basic(md)
    assert "<h2>Summary</h2>" in html_out
    assert 'class="callout-simple"' in html_out
    assert "<table><thead><tr>" in html_out
    assert "badge-fact" in html_out
    assert 'class="checklist"' in html_out
    assert "checked" in html_out


def test_render_handbook_html_uses_template() -> None:
    html_out = render_handbook_html(
        channel_name="Veritasium",
        channel_url="https://www.youtube.com/@veritasium",
        niche="science explainers",
        kpis=[{"label": "Avg Views", "value": "8M", "note": "[ESTIMATE]"}],
        sections=[
            {
                "kicker": "PHASE 01",
                "title": "Strategy & Positioning",
                "in_simple_words": "Explain surprising science through stories.",
                "markdown": "Core claim [FACT] and interpretation [OUR READ].",
            }
        ],
        template_path=default_templates_dir() / "handbook.html",
    )
    assert "Veritasium" in html_out
    assert "#FF3D3D" in html_out
    assert "@page" in html_out
    assert "counter(page)" in html_out
    assert "badge-fact" in html_out
    assert "badge-estimate" in html_out
    assert "badge-our-read" in html_out
    assert "In simple words" in html_out
    assert "kpi-card" in html_out


def test_templates_json_and_handoff_valid() -> None:
    tdir = default_templates_dir()
    rubric = json.loads((tdir / "scoring-rubric.json").read_text(encoding="utf-8"))
    assert "categories" in rubric
    assert set(rubric["categories"].keys()) == {
        "idea_quality",
        "packaging",
        "hook_0_60s",
    }
    handoff = (tdir / "handoff-notes.md").read_text(encoding="utf-8")
    assert "{{CHANNEL_NAME}}" in handoff
    assert len(handoff.split()) <= 250


def test_cli_subcommands(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    pdir = _write_sample_prompts(tmp_path / "prompts")

    # list-phases --json
    assert main(["list-phases", "--prompts-dir", str(pdir), "--json"]) == 0
    listed = json.loads(capsys.readouterr().out)
    assert len(listed) == 2

    # validate
    assert main(["validate", "--prompts-dir", str(pdir)]) == 0
    assert "OK:" in capsys.readouterr().out

    # render-prompt
    single_out = tmp_path / "one.md"
    assert (
        main(
            [
                "render-prompt",
                "1",
                "--prompts-dir",
                str(pdir),
                "--channel",
                "Veritasium",
                "--url",
                "https://www.youtube.com/@veritasium",
                "--niche",
                "science explainers",
                "--out",
                str(single_out),
            ]
        )
        == 0
    )
    assert "Veritasium" in single_out.read_text(encoding="utf-8")
    capsys.readouterr()

    # render-all
    all_out = tmp_path / "rendered"
    assert (
        main(
            [
                "render-all",
                "--prompts-dir",
                str(pdir),
                "--channel",
                "Veritasium",
                "--url",
                "https://www.youtube.com/@veritasium",
                "--niche",
                "science explainers",
                "--out",
                str(all_out),
            ]
        )
        == 0
    )
    assert len(list(all_out.glob("phase-*.md"))) == 2
    capsys.readouterr()

    # init-workspace
    ws_dir = tmp_path / "ws"
    assert (
        main(
            [
                "init-workspace",
                "--dir",
                str(ws_dir),
                "--channel",
                "Veritasium",
                "--url",
                "https://www.youtube.com/@veritasium",
                "--niche",
                "science explainers",
            ]
        )
        == 0
    )
    assert (ws_dir / "workspace.json").is_file()
    assert (ws_dir / "handoffs" / "handoff-notes-template.md").is_file()
    assert (ws_dir / "data" / "scoring-rubric.json").is_file()
    capsys.readouterr()

    # render-handbook
    note_file = tmp_path / "phase1.md"
    note_file.write_text("Key takeaway [CLAIM] and [FACT].\n", encoding="utf-8")
    hb_out = tmp_path / "handbook.html"
    assert (
        main(
            [
                "render-handbook",
                "--input",
                str(note_file),
                "--channel",
                "Veritasium",
                "--url",
                "https://www.youtube.com/@veritasium",
                "--niche",
                "science explainers",
                "--out",
                str(hb_out),
            ]
        )
        == 0
    )
    hb_text = hb_out.read_text(encoding="utf-8")
    assert "badge-claim" in hb_text
    assert "badge-fact" in hb_text


def test_real_prompts_if_present() -> None:
    pdir = default_prompts_dir()
    if not pdir.is_dir() or not list(pdir.glob("phase-*.md")):
        pytest.skip("Real prompts/phase-*.md files not present yet")
    errors = validate_prompts(pdir)
    assert errors == [], f"Prompt validation errors: {errors}"


def test_skill_md_and_zip_bundle() -> None:
    import zipfile

    repo_root = Path(__file__).resolve().parents[1]
    skill_md = repo_root / "SKILL.md"
    assert skill_md.is_file(), "Root SKILL.md must exist"
    fm, body = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
    assert fm.get("name") == "yt-channel-cloner"
    assert "description" in fm and len(str(fm["description"])) > 50
    assert "Stage 2: Generate the Channel-Clone Video-Creator Skill" in body

    zip_path = repo_root / "yt-channel-cloner-skill.zip"
    assert zip_path.is_file(), "yt-channel-cloner-skill.zip must exist at repo root"
    with zipfile.ZipFile(zip_path, "r") as zf:
        names = set(zf.namelist())
    # Verify single top-level folder per Agent Skills spec (agentskills.io)
    assert all(n.startswith("yt-channel-cloner/") for n in names)
    assert "yt-channel-cloner/SKILL.md" in names
    assert "yt-channel-cloner/references/01-10-phase-framework.md" in names
    assert "yt-channel-cloner/references/02-visual-and-video-analysis-protocol.md" in names
    assert "yt-channel-cloner/references/03-channel-skill-generator-spec.md" in names
    assert "yt-channel-cloner/references/04-video-production-pipeline.md" in names
    assert "yt-channel-cloner/templates/generated-channel-skill-template.md" in names
    assert "yt-channel-cloner/examples/veritasium-style-video-creator/SKILL.md" in names
    assert "yt-channel-cloner/examples/zackdfilms-style-video-creator/SKILL.md" in names
    assert "yt-channel-cloner/scripts/analyze_channel.py" in names
    assert "yt-channel-cloner/scripts/package_generated_skill.py" in names
    phase_files = [n for n in names if n.startswith("yt-channel-cloner/references/phases/phase-")]
    assert len(phase_files) == 10


def test_channel_dna_schema_and_compiler() -> None:
    from yt_cloner.dna import (
        compile_chatgpt_project_instructions,
        compile_skill_markdown,
        validate_channel_dna,
    )

    repo_root = Path(__file__).resolve().parents[1]
    mkbhd_dna_path = repo_root / "examples" / "mkbhd-style-video-creator" / "channel_dna.json"
    dna = json.loads(mkbhd_dna_path.read_text(encoding="utf-8"))
    assert validate_channel_dna(dna) == []

    skill_md = compile_skill_markdown(dna)
    assert "name: mkbhd-style-video-creator" in skill_md
    assert "#FF0000" in skill_md

    cgpt = compile_chatgpt_project_instructions(dna)
    assert len(cgpt) <= 7800
    assert "#FF0000" in cgpt
    assert "[Product Name] [Review/Impressions]: [2-4 Word Verdict]!" in cgpt


def test_rss_url_builder_and_chapter_parser() -> None:
    from yt_cloner.rss import build_rss_url, parse_chapters, parse_rss_xml

    cid = "UCBJycsmduvYEL83R_U4JriQ"
    assert build_rss_url(cid, "longform").endswith("playlist_id=UULFBJycsmduvYEL83R_U4JriQ")
    assert build_rss_url(cid, "shorts").endswith("playlist_id=UUSHBJycsmduvYEL83R_U4JriQ")

    desc = "16:9 at 10:30 AM EST (John 3:16)\n0:00 Intro\n1:13 First Gen\n3:21 Hardware"
    parsed_ch = parse_chapters(desc)
    assert parsed_ch["valid_chapters"] is True
    assert len(parsed_ch["chapters"]) == 3

    xml = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns:yt="http://www.youtube.com/xml/schemas/2015" xmlns:media="http://search.yahoo.com/mrss/" xmlns="http://www.w3.org/2005/Atom">
  <title>Test</title><yt:channelId>UCBJycsmduvYEL83R_U4JriQ</yt:channelId>
  <entry>
    <yt:videoId>ESABTN4VtrA</yt:videoId><title>Demo</title>
    <link rel="alternate" href="https://www.youtube.com/watch?v=ESABTN4VtrA"/>
    <published>2026-10-21T15:00:00+00:00</published><updated>2026-10-21T16:00:00+00:00</updated>
    <media:group><media:description>0:00 A\n0:15 B\n0:45 C</media:description>
    <media:community><media:statistics views="42000"/></media:community></media:group>
  </entry>
</feed>"""
    feed = parse_rss_xml(xml)
    assert feed["entry_count"] == 1
    assert feed["entries"][0]["views"] == 42000
    assert feed["entries"][0]["has_valid_chapters"] is True
