"""Canonical channel_dna.json v1 validator and multi-target skill compiler (P4).

Zero external runtime dependencies (stdlib only):
- Validates channel_dna.json against templates/channel_dna.v1.schema.json
  plus semantic invariants (beat percentage sum == 100 +/- 2, range ordering).
- Compiles channel_dna.json into:
  (a) Universal Agent Skill bundle (SKILL.md + references/channel_dna.json)
  (b) Deterministic <= 7,800-char ChatGPT Project Instructions (200-char CRLF
      safety buffer under the 8,000-char UI cap) preserving every hex color
      and priority-1 title formula verbatim.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

MAX_CHATGPT_CHARS = 7800


def _type_matches(val: Any, expected: str) -> bool:
    if expected == "object":
        return isinstance(val, dict)
    if expected == "array":
        return isinstance(val, list)
    if expected == "string":
        return isinstance(val, str)
    if expected == "boolean":
        return isinstance(val, bool)
    if expected == "integer":
        return isinstance(val, int) and not isinstance(val, bool)
    if expected == "number":
        return isinstance(val, (int, float)) and not isinstance(val, bool)
    return True


def _validate_node(val: Any, schema: dict[str, Any], path: str, errors: list[str]) -> None:
    expected_type = schema.get("type")
    if expected_type and not _type_matches(val, expected_type):
        errors.append(f"{path}: expected {expected_type}, got {type(val).__name__}")
        return

    if "enum" in schema and val not in schema["enum"]:
        errors.append(f"{path}: value {val!r} not in allowed enum {schema['enum']}")

    if isinstance(val, str):
        if "minLength" in schema and len(val) < schema["minLength"]:
            errors.append(f"{path}: string length {len(val)} < minLength {schema['minLength']}")
        if "pattern" in schema and not re.search(schema["pattern"], val):
            errors.append(f"{path}: string {val!r} does not match pattern {schema['pattern']}")

    if isinstance(val, (int, float)) and not isinstance(val, bool):
        if "minimum" in schema and val < schema["minimum"]:
            errors.append(f"{path}: {val} < minimum {schema['minimum']}")
        if "maximum" in schema and val > schema["maximum"]:
            errors.append(f"{path}: {val} > maximum {schema['maximum']}")

    if isinstance(val, list):
        if "minItems" in schema and len(val) < schema["minItems"]:
            errors.append(f"{path}: array length {len(val)} < minItems {schema['minItems']}")
        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for idx, item in enumerate(val):
                _validate_node(item, item_schema, f"{path}[{idx}]", errors)

    if isinstance(val, dict):
        props = schema.get("properties", {})
        for req in schema.get("required", []):
            if req not in val:
                errors.append(f"{path}: missing required key '{req}'")
        if schema.get("additionalProperties") is False:
            for k in val:
                if k not in props:
                    errors.append(f"{path}: unexpected key '{k}'")
        for k, subval in val.items():
            if k in props:
                _validate_node(subval, props[k], f"{path}.{k}", errors)


def default_schema_path() -> Path:
    return Path(__file__).resolve().parents[2] / "templates" / "channel_dna.v1.schema.json"


def validate_channel_dna(dna: dict[str, Any], schema_path: Path | None = None) -> list[str]:
    """Validate a channel_dna.json dict against v1 schema and semantic invariants."""
    schema_file = schema_path or default_schema_path()
    schema = json.loads(schema_file.read_text(encoding="utf-8"))
    errors: list[str] = []
    _validate_node(dna, schema, "$", errors)

    # Semantic invariants beyond Draft 2020-12 JSON Schema
    beats = dna.get("story_spine", {}).get("beats")
    if isinstance(beats, list) and beats:
        total_pct = sum(b.get("target_pct", 0) for b in beats if isinstance(b, dict))
        if not (98 <= total_pct <= 102):
            errors.append(f"$.story_spine.beats: target_pct sum is {total_pct}, expected 100 (+/-2)")

    for label, pair in (
        ("$.voice_dna.wpm_range", dna.get("voice_dna", {}).get("wpm_range")),
        ("$.packaging.title_char_target", dna.get("packaging", {}).get("title_char_target")),
        ("$.tracks.longform_16x9.duration_sec_range", dna.get("tracks", {}).get("longform_16x9", {}).get("duration_sec_range")),
        ("$.tracks.shorts_9x16.duration_sec_range", dna.get("tracks", {}).get("shorts_9x16", {}).get("duration_sec_range")),
    ):
        if isinstance(pair, list) and len(pair) >= 2 and all(isinstance(x, (int, float)) for x in pair[:2]):
            if pair[0] > pair[1]:
                errors.append(f"{label}: min {pair[0]} > max {pair[1]}")

    return errors


def _slugify(handle_or_name: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "-", handle_or_name.lower().lstrip("@")).strip("-")
    return f"{cleaned}-style-video-creator"[:64].strip("-")


def compile_skill_markdown(dna: dict[str, Any]) -> str:
    """Compile validated channel_dna.json into a universal SKILL.md."""
    ch = dna["channel"]
    slug = _slugify(ch["handle"])
    lf = dna["tracks"]["longform_16x9"]
    sh = dna["tracks"]["shorts_9x16"]
    vis = dna["visual_dna"]
    pal = vis["palette_hex"]
    voice = dna["voice_dna"]
    pkg = dna["packaging"]
    spine = dna["story_spine"]

    primary_aspect = "16:9" if lf["enabled"] else "9:16"
    desc = (
        f"End-to-end {primary_aspect} {ch['primary_language']} video creator modeled on "
        f"{ch['name']} ({ch['handle']}): verified topic research, packaging formulas, "
        f"hook engineering, voice/WPM scripting, visual storyboard, and publishing kit."
    ).replace('"', "'")

    formulas = sorted(pkg["title_formulas"], key=lambda x: (x["priority"], x["id"]))
    formula_lines = "\n".join(
        f"- **[P{f['priority']}]** `{f['pattern']}` *(e.g., {f['example']})*" for f in formulas
    )
    hook_lines = "\n".join(f"- {h}" for h in spine["hook_rules"])
    beat_lines = "\n".join(
        f"| {b['order']} | {b['name']} | {b['target_pct']}% | {b['purpose']} |"
        for b in sorted(spine["beats"], key=lambda x: x["order"])
    )
    thumb_lines = "\n".join(f"- {r}" for r in pkg["thumbnail_rules"])
    anti_lines = "\n".join(f"- {a}" for a in pkg["anti_patterns"])
    tone_lines = "\n".join(f"- {t}" for t in voice["tone_rules"])
    net_lines = "\n".join(
        f"- **{n['handle']}** ({n['role']}): {n['relation_evidence']} {n['provenance']}"
        for n in dna.get("sister_network", [])
    ) or "- None documented."

    return f"""---
name: {slug}
description: "{desc}"
---

# {ch['name']}-Style Video Creator

Compiled automatically from canonical `channel_dna.json` (`v{dna['schema_version']}`) for **{ch['name']}** (`{ch['handle']}` · `{ch['channel_id']}`).

> **Originality Rule:** Clone the structure, visual grammar, pacing, and retention craft — never copy exact scripts, copyrighted assets, or likenesses.

## 1. Dual-Track Benchmarks
- **Long-Form (`16:9`):** Enabled=`{lf['enabled']}` · Duration `{lf['duration_sec_range'][0]}–{lf['duration_sec_range'][1]}s` · `{lf['uploads_per_week']}/wk` · RSS `{lf['rss_playlist_prefix']}` {lf['provenance']}
- **Shorts (`9:16`):** Enabled=`{sh['enabled']}` · Duration `{sh['duration_sec_range'][0]}–{sh['duration_sec_range'][1]}s` · `{sh['uploads_per_week']}/wk` · RSS `{sh['rss_playlist_prefix']}` {sh['provenance']}

### Sister-Channel Network
{net_lines}

## 2. Packaging & Title Formulas (Target: {pkg['title_char_target'][0]}–{pkg['title_char_target'][1]} chars)
{formula_lines}

### Thumbnail Rules
{thumb_lines}

### Anti-Patterns (Avoid)
{anti_lines}

## 3. Hook & Story Spine
{hook_lines}

| # | Beat | Share | Purpose |
| :---: | --- | :---: | --- |
{beat_lines}

- **CTA Rule:** {spine['cta_rule']}

## 4. Visual & Audio DNA
- **Hex Palette:** BG `{pal['bg']}` · Primary `{pal['primary']}` · Accent `{pal['accent']}` · Text `{pal['text']}` · Warning `{pal['warning']}` {vis['provenance']}
- **Typography:** Display `{vis['typography']['display_font']}` · Body `{vis['typography']['body_font']}` · Subtitles: {vis['typography']['subtitle_style']}
- **Safe Zones:** Shorts `{vis['safe_zones']['shorts_9x16_px']}` · Long-Form `{vis['safe_zones']['longform_16x9_px']}`
- **Pacing Beat:** `{vis['pacing_beat_sec']}s`
- **Voice & WPM:** `{voice['wpm_range'][0]}–{voice['wpm_range'][1]} WPM` · Register: {voice['register']} {voice['provenance']}
{tone_lines}
- **Banned Phrases:** {", ".join(voice['banned_phrases']) or "None"}
"""


def compile_chatgpt_project_instructions(dna: dict[str, Any], max_chars: int = MAX_CHATGPT_CHARS) -> str:
    """Deterministically compile channel_dna.json into <= 7,800-char ChatGPT Project instructions.

    Guarantees all palette hex codes and priority-1 title formulas survive verbatim.
    """
    ch = dna["channel"]
    lf = dna["tracks"]["longform_16x9"]
    sh = dna["tracks"]["shorts_9x16"]
    vis = dna["visual_dna"]
    pal = vis["palette_hex"]
    voice = dna["voice_dna"]
    pkg = dna["packaging"]
    spine = dna["story_spine"]

    # T0 (Never Drop): identity, tracks, exact hex palette, typography, safe zones, WPM
    t0 = (
        f"ROLE: Produce original {ch['primary_language']} videos modeled on {ch['name']} ({ch['handle']}, niche: {ch.get('niche', 'general')}). Never copy verbatim scripts/footage.\n"
        f"TRACKS: Long-Form 16:9 (enabled={lf['enabled']}, {lf['duration_sec_range'][0]}-{lf['duration_sec_range'][1]}s, {lf['uploads_per_week']}/wk) | "
        f"Shorts 9:16 (enabled={sh['enabled']}, {sh['duration_sec_range'][0]}-{sh['duration_sec_range'][1]}s, {sh['uploads_per_week']}/wk).\n"
        f"HEX PALETTE: bg={pal['bg']} primary={pal['primary']} accent={pal['accent']} text={pal['text']} warning={pal['warning']}.\n"
        f"TYPOGRAPHY & SAFE ZONES: display={vis['typography']['display_font']}; body={vis['typography']['body_font']}; subs={vis['typography']['subtitle_style']}; "
        f"shorts_safe={vis['safe_zones']['shorts_9x16_px']}; longform_safe={vis['safe_zones']['longform_16x9_px']}; beat={vis['pacing_beat_sec']}s.\n"
        f"VOICE: {voice['wpm_range'][0]}-{voice['wpm_range'][1]} WPM; register={voice['register']}."
    )

    # T1 (Never Drop): priority-sorted title formula patterns + hook rules
    formulas = sorted(pkg["title_formulas"], key=lambda x: (x["priority"], x["id"]))
    t1_formulas = "; ".join(f"[P{f['priority']}] {f['pattern']}" for f in formulas)
    t1_hooks = " | ".join(spine["hook_rules"])
    t1 = (
        f"TITLE FORMULAS ({pkg['title_char_target'][0]}-{pkg['title_char_target'][1]} chars): {t1_formulas}\n"
        f"HOOK RULES: {t1_hooks}"
    )

    if len(t0) + len(t1) + 2 > max_chars:
        raise ValueError(f"T0+T1 ({len(t0)+len(t1)+2} chars) exceed hard budget {max_chars}.")

    sections = [t0, t1]
    remaining = max_chars - (len(t0) + len(t1) + 2)

    # T2: story spine beats, tone, banned phrases, CTA
    beats_compact = " -> ".join(
        f"{b['order']}.{b['name']}({b['target_pct']}%): {b['purpose']}"
        for b in sorted(spine["beats"], key=lambda x: x["order"])
    )
    t2 = (
        f"STORY SPINE: {beats_compact}\n"
        f"TONE: {'; '.join(voice['tone_rules'])}\n"
        f"BANNED: {', '.join(voice['banned_phrases']) or 'None'}\n"
        f"CTA: {spine['cta_rule']}"
    )

    # T3: thumbnail rules, anti-patterns, chapters, provenance reminder
    t3 = (
        f"THUMBNAIL RULES: {'; '.join(pkg['thumbnail_rules'])}\n"
        f"AVOID: {'; '.join(pkg['anti_patterns'])}\n"
        f"CHAPTERS: {' | '.join(spine['chapter_template'])}\n"
        f"PROVENANCE: Tag all metrics with [FACT], [ESTIMATE], [CLAIM], [THIRD-PARTY TEARDOWN], or [OUR READ]."
    )

    # T4: optional spill (sister network + top examples)
    ex_lines = "; ".join(f"{f['id']}: {f['example']}" for f in formulas[:3])
    net_handles = ", ".join(n["handle"] for n in dna.get("sister_network", [])) or "None"
    t4 = f"EXAMPLES: {ex_lines}\nSISTER NETWORK: {net_handles}\nFull evidence: see attached channel_dna.json."

    for block in (t2, t3, t4):
        if len(block) + 2 <= remaining:
            sections.append(block)
            remaining -= len(block) + 2
        elif remaining > 120:
            truncated = block[: remaining - 45].rstrip() + " ... (see channel_dna.json)"
            sections.append(truncated)
            remaining -= len(truncated) + 2

    out = "\n\n".join(sections).replace("\r\n", "\n")
    # Self-check invariants
    assert len(out) <= max_chars, f"Compiled ChatGPT prompt exceeded {max_chars} chars ({len(out)})"
    for hx in pal.values():
        assert hx in out, f"Missing hex {hx} in compiled ChatGPT instructions"
    for f in formulas:
        if f["priority"] == 1:
            assert f["pattern"] in out, f"Missing P1 formula {f['pattern']} in compiled ChatGPT instructions"
    return out
