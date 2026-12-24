#!/usr/bin/env python3
"""Package any generated <channel-slug>-video-creator/ folder into a universal .zip skill.

Follows the open Agent Skills specification (agentskills.io):
- Single top-level folder `<skill-name>/` inside the .zip (matching YAML `name:`)
- Valid lowercase-hyphen `name` and non-empty `description` in `SKILL.md`
- Strips unsupported Gemini Skills binary media (.mp4/.mp3/.doc/.xls/.ppt)
- Enforces the 100 MB Gemini Skills archive ceiling
"""

from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path

BANNED_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".mp3", ".wav", ".doc", ".xls", ".ppt"}
MAX_ZIP_BYTES = 100 * 1024 * 1024  # 100 MB Gemini Skills limit


def validate_skill_md(skill_md: Path) -> tuple[str, str]:
    """Ensure SKILL.md exists and contains valid YAML frontmatter with name & description."""
    if not skill_md.is_file():
        raise FileNotFoundError(f"Missing required SKILL.md at {skill_md}")
    text = skill_md.read_text(encoding="utf-8")
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, flags=re.DOTALL)
    if not match:
        raise ValueError("SKILL.md must start with YAML frontmatter enclosed in --- delimiters.")
    fm = match.group(1)
    name_m = re.search(r"^name:\s*(.+)$", fm, flags=re.MULTILINE)
    desc_m = re.search(r"^description:\s*(.+)$", fm, flags=re.MULTILINE)
    if not name_m or not desc_m:
        raise ValueError("SKILL.md frontmatter must define both 'name' and 'description'.")
    skill_name = name_m.group(1).strip().strip('"').strip("'")
    desc_preview = desc_m.group(1).strip().strip('"').strip("'")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", skill_name) or len(skill_name) > 64:
        raise ValueError(
            f"Invalid skill name '{skill_name}': must be 1-64 chars lowercase a-z, 0-9, single hyphens."
        )
    if any(word in skill_name for word in ("claude", "anthropic")):
        raise ValueError(f"Skill name '{skill_name}' contains reserved word (claude/anthropic).")
    return skill_name, desc_preview


def package_skill_dir(skill_dir: Path, out_zip: Path | None = None) -> Path:
    """Create a universal Agent Skill .zip with `<skill-name>/` as the sole top-level folder."""
    skill_dir = skill_dir.resolve()
    skill_name, _ = validate_skill_md(skill_dir / "SKILL.md")
    if out_zip is None:
        out_zip = skill_dir.parent / f"{skill_name}-skill.zip"
    out_zip.parent.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(skill_dir.rglob("*")):
            if path.is_dir():
                continue
            if any(part.startswith(".") or part == "__pycache__" for part in path.parts):
                continue
            if path.suffix.lower() in BANNED_EXTENSIONS:
                continue
            rel = path.relative_to(skill_dir).as_posix()
            arcname = f"{skill_name}/{rel}"
            zf.write(path, arcname=arcname)

    size = out_zip.stat().st_size
    if size > MAX_ZIP_BYTES:
        raise ValueError(f"Archive size {size:,} bytes exceeds 100 MB Gemini Skills limit.")
    return out_zip


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate and zip a generated channel-clone skill directory (Agent Skills spec)."
    )
    parser.add_argument("skill_dir", type=Path, help="Path to directory containing SKILL.md")
    parser.add_argument("--out", type=Path, default=None, help="Output .zip path")
    args = parser.parse_args(argv)

    try:
        zip_path = package_skill_dir(args.skill_dir, args.out)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"OK: Packaged universal skill archive -> {zip_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
