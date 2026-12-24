"""Handbook HTML renderer with color-coded evidence tags and optional PDF export."""

from __future__ import annotations

from datetime import datetime, timezone
import html
from pathlib import Path
import re
from typing import Any, Mapping, Sequence

from .prompts import default_templates_dir

EVIDENCE_TAGS: dict[str, tuple[str, str]] = {
    "FACT": ("badge-fact", "FACT"),
    "ESTIMATE": ("badge-estimate", "ESTIMATE"),
    "CLAIM": ("badge-claim", "CLAIM"),
    "OUR READ": ("badge-our-read", "OUR READ"),
}

_EVIDENCE_RE = re.compile(r"\[(FACT|ESTIMATE|CLAIM|OUR READ)\]")
_INLINE_CODE_RE = re.compile(r"`([^`]+)`")
_BOLD_RE = re.compile(r"\*\*([^*]+)\*\*")
_ITALIC_RE = re.compile(r"(?<!\*)\*([^*]+)\*(?!\*)")
_LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
_CHECKLIST_RE = re.compile(r"^\s*[-*]\s+\[([ xX])\]\s+(.*)$")
_BULLET_RE = re.compile(r"^\s*[-*]\s+(.*)$")
_ORDERED_RE = re.compile(r"^\s*\d+\.\s+(.*)$")
_TABLE_SEP_RE = re.compile(r"^\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?$")


def default_handbook_template() -> Path:
    """Return the path to the bundled handbook.html template."""
    return default_templates_dir() / "handbook.html"


def tag_evidence_html(text: str) -> str:
    """Replace ``[FACT]``, ``[ESTIMATE]``, ``[CLAIM]``, ``[OUR READ]`` with badges."""

    def _repl(match: re.Match[str]) -> str:
        key = match.group(1)
        css_class, label = EVIDENCE_TAGS[key]
        return f'<span class="badge {css_class}">{label}</span>'

    return _EVIDENCE_RE.sub(_repl, text)


def _format_inline(raw_text: str) -> str:
    escaped = html.escape(raw_text, quote=False)
    # Protect inline code segments from markdown/badge replacement inside code.
    code_tokens: list[str] = []

    def _stash_code(match: re.Match[str]) -> str:
        token = f"\x00CODE{len(code_tokens)}\x00"
        code_tokens.append(f"<code>{match.group(1)}</code>")
        return token

    text = _INLINE_CODE_RE.sub(_stash_code, escaped)
    text = _LINK_RE.sub(
        lambda m: f'<a href="{html.escape(m.group(2), quote=True)}">{m.group(1)}</a>',
        text,
    )
    text = _BOLD_RE.sub(r"<strong>\1</strong>", text)
    text = _ITALIC_RE.sub(r"<em>\1</em>", text)
    text = tag_evidence_html(text)

    for idx, snippet in enumerate(code_tokens):
        text = text.replace(f"\x00CODE{idx}\x00", snippet)
    return text


def _split_table_row(line: str) -> list[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [cell.strip() for cell in stripped.split("|")]


def markdown_to_html_basic(md: str) -> str:
    """Convert common Markdown constructs into print-ready semantic HTML."""
    lines = md.splitlines()
    out: list[str] = []
    i = 0

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Fenced code blocks
        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            code_lines: list[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            if i < len(lines):
                i += 1
            cls = f' class="language-{html.escape(lang, quote=True)}"' if lang else ""
            out.append(f"<pre><code{cls}>{html.escape(chr(10).join(code_lines))}</code></pre>")
            continue

        # Horizontal rule
        if re.fullmatch(r"(-{3,}|\*{3,}|_{3,})", stripped):
            out.append("<hr />")
            i += 1
            continue

        # Headings
        hm = _HEADING_RE.match(stripped)
        if hm:
            level = len(hm.group(1))
            out.append(f"<h{level}>{_format_inline(hm.group(2).strip())}</h{level}>")
            i += 1
            continue

        # Tables
        if (
            "|" in stripped
            and i + 1 < len(lines)
            and _TABLE_SEP_RE.match(lines[i + 1].strip())
        ):
            headers = _split_table_row(stripped)
            i += 2
            rows: list[list[str]] = []
            while i < len(lines) and "|" in lines[i].strip() and lines[i].strip():
                rows.append(_split_table_row(lines[i]))
                i += 1
            out.append("<table><thead><tr>")
            for h in headers:
                out.append(f"<th>{_format_inline(h)}</th>")
            out.append("</tr></thead><tbody>")
            for row in rows:
                out.append("<tr>")
                for col_idx in range(len(headers)):
                    cell = row[col_idx] if col_idx < len(row) else ""
                    out.append(f"<td>{_format_inline(cell)}</td>")
                out.append("</tr>")
            out.append("</tbody></table>")
            continue

        # Blockquotes / "In simple words" callout boxes
        if stripped.startswith(">"):
            quote_lines: list[str] = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote_lines.append(lines[i].strip().lstrip(">").strip())
                i += 1
            joined = " ".join(quote_lines)
            if joined.lower().startswith("in simple words"):
                out.append(
                    f'<div class="callout-simple"><p>{_format_inline(joined)}</p></div>'
                )
            else:
                out.append(f"<blockquote><p>{_format_inline(joined)}</p></blockquote>")
            continue

        # Checklists
        if _CHECKLIST_RE.match(line):
            out.append('<ul class="checklist">')
            while i < len(lines):
                cm = _CHECKLIST_RE.match(lines[i])
                if not cm:
                    break
                checked = " checked" if cm.group(1).lower() == "x" else ""
                out.append(
                    f'<li><input type="checkbox" disabled{checked} /> '
                    f"{_format_inline(cm.group(2))}</li>"
                )
                i += 1
            out.append("</ul>")
            continue

        # Bullet lists
        if _BULLET_RE.match(line):
            out.append("<ul>")
            while i < len(lines):
                bm = _BULLET_RE.match(lines[i])
                if not bm or _CHECKLIST_RE.match(lines[i]):
                    break
                out.append(f"<li>{_format_inline(bm.group(1))}</li>")
                i += 1
            out.append("</ul>")
            continue

        # Ordered lists
        if _ORDERED_RE.match(line):
            out.append("<ol>")
            while i < len(lines):
                om = _ORDERED_RE.match(lines[i])
                if not om:
                    break
                out.append(f"<li>{_format_inline(om.group(1))}</li>")
                i += 1
            out.append("</ol>")
            continue

        # Paragraph
        para_lines: list[str] = [stripped]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith(("#", ">", "```"))
                or _BULLET_RE.match(lines[i])
                or _ORDERED_RE.match(lines[i])
                or _CHECKLIST_RE.match(lines[i])
                or re.fullmatch(r"(-{3,}|\*{3,}|_{3,})", nxt)
            ):
                break
            para_lines.append(nxt)
            i += 1
        out.append(f"<p>{_format_inline(' '.join(para_lines))}</p>")

    return "\n".join(out)


def _render_kpis(kpis: Sequence[Mapping[str, Any]] | None) -> str:
    if not kpis:
        return ""
    cards: list[str] = []
    for kpi in kpis:
        label = html.escape(str(kpi.get("label", "")))
        value = html.escape(str(kpi.get("value", "")))
        note = kpi.get("note", "")
        note_html = f'<div class="kpi-note">{_format_inline(str(note))}</div>' if note else ""
        cards.append(
            f'<div class="kpi-card">'
            f'<div class="kpi-label">{label}</div>'
            f'<div class="kpi-value">{value}</div>'
            f"{note_html}</div>"
        )
    return '<div class="kpi-grid">' + "".join(cards) + "</div>"


def _render_sections(sections: Sequence[Mapping[str, Any]]) -> str:
    blocks: list[str] = []
    for idx, section in enumerate(sections, start=1):
        sec_title = html.escape(str(section.get("title") or f"Section {idx}"))
        kicker = html.escape(str(section.get("kicker") or f"PHASE {idx:02d}"))
        if "html" in section and section["html"]:
            body_html = tag_evidence_html(str(section["html"]))
        else:
            body_html = markdown_to_html_basic(str(section.get("markdown") or ""))
        simple_words = section.get("in_simple_words")
        simple_html = ""
        if simple_words:
            simple_html = (
                '<div class="callout-simple">'
                '<div class="callout-title">In simple words</div>'
                f"<p>{_format_inline(str(simple_words))}</p>"
                "</div>"
            )
        blocks.append(
            f'<section class="handbook-section">'
            f'<div class="section-kicker">{kicker}</div>'
            f"<h2>{sec_title}</h2>"
            f"{simple_html}"
            f"{body_html}"
            f"</section>"
        )
    return "\n".join(blocks)


def render_handbook_html(
    *,
    title: str = "Channel Cloning Handbook",
    subtitle: str = "10-Phase YouTube Reverse-Engineering Report",
    channel_name: str,
    channel_url: str,
    niche: str,
    sections: Sequence[Mapping[str, Any]] | None = None,
    kpis: Sequence[Mapping[str, Any]] | None = None,
    generated_at: str | None = None,
    footer_note: str = "Built with yt-channel-cloner • Evidence-tagged analysis",
    template_path: Path | None = None,
) -> str:
    """Render the A4 print-to-PDF handbook HTML template."""
    tpl_file = Path(template_path) if template_path else default_handbook_template()
    if not tpl_file.is_file():
        raise FileNotFoundError(f"Handbook template not found: {tpl_file}")
    template = tpl_file.read_text(encoding="utf-8")

    timestamp = generated_at or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    kpis_html = _render_kpis(kpis)
    sections_html = _render_sections(sections or [])

    replacements = {
        "{{REPORT_TITLE}}": html.escape(title),
        "{{REPORT_SUBTITLE}}": html.escape(subtitle),
        "{{CHANNEL_NAME}}": html.escape(channel_name),
        "{{CHANNEL_URL}}": html.escape(channel_url, quote=True),
        "{{YOUR_NICHE}}": html.escape(niche),
        "{{GENERATED_AT}}": html.escape(timestamp),
        "{{KPIS_HTML}}": kpis_html,
        "{{SECTIONS_HTML}}": sections_html,
        "{{FOOTER_NOTE}}": html.escape(footer_note),
    }
    rendered = template
    for key, value in replacements.items():
        rendered = rendered.replace(key, value)
    return rendered


def export_pdf(html_path: Path, pdf_path: Path) -> Path:
    """Export a rendered HTML handbook to PDF using optional ``weasyprint``."""
    try:
        from weasyprint import HTML  # type: ignore[import-not-found]
    except ImportError as exc:
        raise RuntimeError(
            "weasyprint is not installed, so direct PDF export is unavailable.\n"
            "Install the optional pdf extra:\n"
            '  pip install "yt-channel-cloner[pdf]"\n'
            "Or open the generated HTML file in Chrome/Edge/Safari and use "
            "Print -> Save as PDF (A4 portrait, Background graphics enabled)."
        ) from exc

    src = Path(html_path)
    dst = Path(pdf_path)
    dst.parent.mkdir(parents=True, exist_ok=True)
    HTML(filename=str(src)).write_pdf(str(dst))
    return dst
