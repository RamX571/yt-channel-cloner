"""Command-line interface for yt-channel-cloner."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import sys
from typing import Sequence

from . import __version__
from .fetcher import fetch_channel, save_channel_data
from .prompts import (
    default_prompts_dir,
    default_templates_dir,
    discover_prompts,
    get_prompt,
    render_prompt,
    validate_prompts,
)
from .report import export_pdf, render_handbook_html


def _read_optional_text(path_str: str | None) -> str | None:
    if not path_str:
        return None
    p = Path(path_str)
    if not p.is_file():
        raise FileNotFoundError(f"Handoff notes file not found: {p}")
    return p.read_text(encoding="utf-8")


def _cmd_list_phases(args: argparse.Namespace) -> int:
    prompts_dir = Path(args.prompts_dir) if args.prompts_dir else None
    prompts = discover_prompts(prompts_dir)
    if args.json:
        payload = [
            {
                "phase": p.phase,
                "title": p.title,
                "slug": p.slug,
                "depends_on": p.depends_on,
                "outputs": p.outputs,
                "path": str(p.path),
            }
            for p in prompts
        ]
        print(json.dumps(payload, indent=2))
        return 0

    print(f"{'Phase':<6} {'Slug':<38} {'Depends On':<16} Title")
    print("-" * 92)
    for p in prompts:
        deps = ", ".join(str(d) for d in p.depends_on) if p.depends_on else "-"
        print(f"{p.phase:<6} {p.slug:<38} {deps:<16} {p.title}")
    return 0


def _cmd_render_prompt(args: argparse.Namespace) -> int:
    prompts_dir = Path(args.prompts_dir) if args.prompts_dir else None
    prompt = get_prompt(args.phase, prompts_dir)
    handoff = _read_optional_text(args.handoff)
    rendered = render_prompt(
        prompt,
        channel_name=args.channel,
        channel_link=args.url,
        your_niche=args.niche,
        handoff_notes=handoff,
        include_frontmatter=args.include_frontmatter,
    )
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(rendered, encoding="utf-8")
        print(f"Wrote rendered prompt to {out_path}")
    else:
        print(rendered, end="" if rendered.endswith("\n") else "\n")
    return 0


def _cmd_render_all(args: argparse.Namespace) -> int:
    prompts_dir = Path(args.prompts_dir) if args.prompts_dir else None
    prompts = discover_prompts(prompts_dir)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    handoff = _read_optional_text(args.handoff)

    for prompt in prompts:
        rendered = render_prompt(
            prompt,
            channel_name=args.channel,
            channel_link=args.url,
            your_niche=args.niche,
            handoff_notes=handoff,
            include_frontmatter=args.include_frontmatter,
        )
        target = out_dir / prompt.path.name
        target.write_text(rendered, encoding="utf-8")

    print(f"Rendered {len(prompts)} phase prompt(s) to {out_dir}")
    return 0


def _cmd_init_workspace(args: argparse.Namespace) -> int:
    ws_dir = Path(args.dir)
    ws_dir.mkdir(parents=True, exist_ok=True)
    for sub in ("prompts", "outputs", "handoffs", "data", "reports"):
        (ws_dir / sub).mkdir(exist_ok=True)

    meta = {
        "channel_name": args.channel,
        "channel_url": args.url,
        "your_niche": args.niche,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    (ws_dir / "workspace.json").write_text(
        json.dumps(meta, indent=2) + "\n", encoding="utf-8"
    )

    templates_dir = default_templates_dir()
    handoff_tpl = templates_dir / "handoff-notes.md"
    if handoff_tpl.is_file():
        shutil.copy2(handoff_tpl, ws_dir / "handoffs" / "handoff-notes-template.md")
    rubric_tpl = templates_dir / "scoring-rubric.json"
    if rubric_tpl.is_file():
        shutil.copy2(rubric_tpl, ws_dir / "data" / "scoring-rubric.json")

    if args.channel and args.url and args.niche:
        try:
            prompts = discover_prompts(default_prompts_dir())
            for prompt in prompts:
                rendered = render_prompt(
                    prompt,
                    channel_name=args.channel,
                    channel_link=args.url,
                    your_niche=args.niche,
                )
                (ws_dir / "prompts" / prompt.path.name).write_text(
                    rendered, encoding="utf-8"
                )
        except FileNotFoundError:
            pass

    print(f"Initialized workspace at {ws_dir}")
    return 0


def _cmd_fetch(args: argparse.Namespace) -> int:
    data = fetch_channel(args.target, max_videos=args.max_videos)
    if args.out:
        out_path = save_channel_data(data, Path(args.out))
        print(f"Saved metadata for {data.get('video_count_fetched', 0)} videos to {out_path}")
    else:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    return 0


def _load_sections_from_inputs(input_paths: Sequence[str]) -> list[dict[str, str]]:
    sections: list[dict[str, str]] = []
    for item in input_paths:
        path = Path(item)
        if not path.is_file():
            raise FileNotFoundError(f"Handbook input file not found: {path}")
        if path.suffix.lower() == ".json":
            payload = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(payload, dict) and "sections" in payload:
                sections.extend(payload["sections"])
            else:
                sections.append(
                    {
                        "kicker": "DATA SNAPSHOT",
                        "title": path.stem.replace("-", " ").title(),
                        "markdown": "```json\n" + json.dumps(payload, indent=2) + "\n```",
                    }
                )
        else:
            md_text = path.read_text(encoding="utf-8")
            sections.append(
                {
                    "kicker": path.stem.upper(),
                    "title": path.stem.replace("-", " ").replace("_", " ").title(),
                    "markdown": md_text,
                }
            )
    return sections


def _cmd_render_handbook(args: argparse.Namespace) -> int:
    sections = _load_sections_from_inputs(args.input) if args.input else []
    kpis = None
    if args.input:
        for item in args.input:
            p = Path(item)
            if p.suffix.lower() == ".json" and p.is_file():
                payload = json.loads(p.read_text(encoding="utf-8"))
                if isinstance(payload, dict) and isinstance(payload.get("kpis"), list):
                    kpis = payload["kpis"]
                    break
    if not kpis:
        kpis = [
            {"label": "Target Channel", "value": args.channel},
            {"label": "Your Niche", "value": args.niche},
            {"label": "Sections Included", "value": str(len(sections))},
        ]

    template_path = Path(args.template) if args.template else None
    html_text = render_handbook_html(
        title=args.title,
        channel_name=args.channel,
        channel_url=args.url,
        niche=args.niche,
        kpis=kpis,
        sections=sections,
        template_path=template_path,
    )
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html_text, encoding="utf-8")
    print(f"Wrote handbook HTML to {out_path}")

    if args.pdf:
        pdf_path = Path(args.pdf)
        export_pdf(out_path, pdf_path)
        print(f"Exported handbook PDF to {pdf_path}")
    return 0


def _cmd_validate(args: argparse.Namespace) -> int:
    prompts_dir = Path(args.prompts_dir) if args.prompts_dir else None
    errors = validate_prompts(prompts_dir)
    if errors:
        print("Validation failed:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    prompts = discover_prompts(prompts_dir)
    print(f"OK: validated {len(prompts)} phase prompt(s) with no errors.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Build the top-level argparse parser for ``yt-cloner``."""
    parser = argparse.ArgumentParser(
        prog="yt-cloner",
        description="10-phase YouTube channel reverse-engineering CLI.",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list-phases", help="List discovered phase prompt templates.")
    p_list.add_argument("--prompts-dir", help="Override prompts directory.")
    p_list.add_argument("--json", action="store_true", help="Output as JSON.")
    p_list.set_defaults(func=_cmd_list_phases)

    p_render = sub.add_parser("render-prompt", help="Render a single phase prompt.")
    p_render.add_argument("phase", help="Phase number (e.g. 1), slug, or file stem.")
    p_render.add_argument("--channel", required=True, help="Target channel name.")
    p_render.add_argument("--url", required=True, help="Target channel URL.")
    p_render.add_argument("--niche", required=True, help="Your channel niche.")
    p_render.add_argument("--handoff", help="Path to previous phase handoff notes markdown.")
    p_render.add_argument("--prompts-dir", help="Override prompts directory.")
    p_render.add_argument("--out", help="Output file path (prints to stdout if omitted).")
    p_render.add_argument(
        "--include-frontmatter",
        action="store_true",
        help="Keep YAML frontmatter in rendered output.",
    )
    p_render.set_defaults(func=_cmd_render_prompt)

    p_all = sub.add_parser("render-all", help="Render all phase prompts to a directory.")
    p_all.add_argument("--channel", required=True, help="Target channel name.")
    p_all.add_argument("--url", required=True, help="Target channel URL.")
    p_all.add_argument("--niche", required=True, help="Your channel niche.")
    p_all.add_argument("--out", required=True, help="Output directory.")
    p_all.add_argument("--handoff", help="Optional handoff notes file to append.")
    p_all.add_argument("--prompts-dir", help="Override prompts directory.")
    p_all.add_argument(
        "--include-frontmatter",
        action="store_true",
        help="Keep YAML frontmatter in rendered output.",
    )
    p_all.set_defaults(func=_cmd_render_all)

    p_init = sub.add_parser("init-workspace", help="Create a channel cloning workspace.")
    p_init.add_argument("--dir", required=True, help="Workspace directory path.")
    p_init.add_argument("--channel", default="", help="Target channel name.")
    p_init.add_argument("--url", default="", help="Target channel URL.")
    p_init.add_argument("--niche", default="", help="Your channel niche.")
    p_init.set_defaults(func=_cmd_init_workspace)

    p_fetch = sub.add_parser(
        "fetch", help="Fetch public channel metadata and thumbnail URLs (requires yt-dlp)."
    )
    p_fetch.add_argument("target", help="YouTube @handle or channel URL.")
    p_fetch.add_argument("--max-videos", type=int, default=30, help="Max videos to fetch.")
    p_fetch.add_argument("--out", help="Output JSON file path (prints to stdout if omitted).")
    p_fetch.set_defaults(func=_cmd_fetch)

    p_hb = sub.add_parser(
        "render-handbook", help="Render an A4 print-to-PDF HTML handbook report."
    )
    p_hb.add_argument(
        "--input",
        action="append",
        default=[],
        help="Markdown or JSON section input file (repeatable).",
    )
    p_hb.add_argument("--channel", required=True, help="Target channel name.")
    p_hb.add_argument("--url", default="", help="Target channel URL.")
    p_hb.add_argument("--niche", required=True, help="Your channel niche.")
    p_hb.add_argument(
        "--title", default="Channel Cloning Handbook", help="Report title."
    )
    p_hb.add_argument("--template", help="Override handbook HTML template path.")
    p_hb.add_argument("--out", required=True, help="Output HTML file path.")
    p_hb.add_argument("--pdf", help="Optional PDF output path (requires weasyprint).")
    p_hb.set_defaults(func=_cmd_render_handbook)

    p_val = sub.add_parser("validate", help="Validate all phase prompt templates.")
    p_val.add_argument("--prompts-dir", help="Override prompts directory.")
    p_val.set_defaults(func=_cmd_validate)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for ``yt-cloner``."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except (FileNotFoundError, KeyError, ValueError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
