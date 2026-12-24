#!/usr/bin/env python3
"""Build yt-channel-cloner-skill.zip at repository root.

Follows the open Agent Skills specification (agentskills.io):
places a single top-level folder `yt-channel-cloner/` inside the ZIP archive
containing `SKILL.md`, `references/`, `templates/`, `examples/`, and `scripts/`
so it uploads cleanly to Gemini Skills, Claude Skills / Claude Code, and
ChatGPT Skills / Projects without double-nesting or loose-root validation errors.
"""

from __future__ import annotations

import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_ZIP = REPO_ROOT / "yt-channel-cloner-skill.zip"
SKILL_SLUG = "yt-channel-cloner"


def build_zip(repo_root: Path = REPO_ROOT, output_zip: Path = OUTPUT_ZIP) -> Path:
    """Assemble yt-channel-cloner-skill.zip deterministically from repository sources."""
    entries: list[tuple[Path, str]] = []

    # 1. Root SKILL.md
    entries.append((repo_root / "SKILL.md", f"{SKILL_SLUG}/SKILL.md"))

    # 2. Core skill references
    for path in sorted((repo_root / "skill" / "references").glob("*.md")):
        entries.append((path, f"{SKILL_SLUG}/references/{path.name}"))

    # 3. All 10 parameterized phase prompt templates
    for path in sorted((repo_root / "prompts").glob("phase-*.md")):
        entries.append((path, f"{SKILL_SLUG}/references/phases/{path.name}"))
    prompts_readme = repo_root / "prompts" / "README.md"
    if prompts_readme.is_file():
        entries.append((prompts_readme, f"{SKILL_SLUG}/references/phases/README.md"))

    # 4. Templates (generated skill template + handbook/handoff/rubric)
    for path in sorted((repo_root / "skill" / "templates").glob("*")):
        if path.is_file():
            entries.append((path, f"{SKILL_SLUG}/templates/{path.name}"))
    for path in sorted((repo_root / "templates").glob("*")):
        if path.is_file():
            entries.append((path, f"{SKILL_SLUG}/templates/{path.name}"))

    # 5. Worked real-world channel-clone skill examples
    examples_dir = repo_root / "examples"
    if examples_dir.is_dir():
        for path in sorted(examples_dir.rglob("*.md")):
            rel = path.relative_to(examples_dir).as_posix()
            entries.append((path, f"{SKILL_SLUG}/examples/{rel}"))

    # 6. Helper scripts
    for path in sorted((repo_root / "skill" / "scripts").glob("*.py")):
        entries.append((path, f"{SKILL_SLUG}/scripts/{path.name}"))

    output_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for src, arcname in entries:
            if not src.is_file():
                raise FileNotFoundError(f"Expected file missing: {src}")
            zf.write(src, arcname=arcname)

    return output_zip


if __name__ == "__main__":
    zip_path = build_zip()
    with zipfile.ZipFile(zip_path, "r") as zf:
        names = zf.namelist()
    print(f"Built {zip_path.name} ({zip_path.stat().st_size:,} bytes, {len(names)} files)")
    for name in names:
        print(f"  - {name}")
