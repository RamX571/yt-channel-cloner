"""Prompt discovery, stdlib YAML frontmatter parsing, rendering, and validation."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import re
from typing import Any

REQUIRED_FRONTMATTER_KEYS = ("phase", "title", "slug", "depends_on", "outputs")
REQUIRED_PLACEHOLDERS = ("{{CHANNEL_NAME}}", "{{CHANNEL_LINK}}", "{{YOUR_NICHE}}")

_FRONTMATTER_RE = re.compile(r"\A---\s*\r?\n(.*?)\r?\n---\s*(?:\r?\n|\Z)", re.DOTALL)


@dataclass(slots=True)
class PhasePrompt:
    """Represents a single phase prompt Markdown template."""

    phase: int
    title: str
    slug: str
    depends_on: list[Any]
    outputs: list[str]
    path: Path
    frontmatter: dict[str, Any] = field(default_factory=dict)
    body: str = ""
    raw: str = ""


def default_repo_root() -> Path:
    """Locate the repository root containing prompts/ and templates/."""
    cwd = Path.cwd()
    for candidate in (cwd, *cwd.parents):
        if (candidate / "prompts").is_dir() and (candidate / "templates").is_dir():
            return candidate
    module_root = Path(__file__).resolve().parents[2]
    if (module_root / "prompts").is_dir() or (module_root / "templates").is_dir():
        return module_root
    return cwd


def default_prompts_dir() -> Path:
    """Return the default prompts/ directory path."""
    return default_repo_root() / "prompts"


def default_templates_dir() -> Path:
    """Return the default templates/ directory path."""
    return default_repo_root() / "templates"


def _strip_quotes(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1]
    return value


def _parse_scalar(value: str) -> Any:
    raw = value.strip()
    if not raw or raw.lower() in ("null", "none", "~"):
        return None
    if raw.lower() == "true":
        return True
    if raw.lower() == "false":
        return False
    if raw.startswith("[") and raw.endswith("]"):
        return _parse_inline_list(raw[1:-1])
    if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in ("'", '"'):
        return raw[1:-1]
    if re.fullmatch(r"-?\d+", raw):
        return int(raw)
    if re.fullmatch(r"-?\d+\.\d+", raw):
        return float(raw)
    return raw


def _parse_inline_list(inner: str) -> list[Any]:
    inner = inner.strip()
    if not inner:
        return []
    items: list[str] = []
    buf: list[str] = []
    quote: str | None = None
    for ch in inner:
        if quote is not None:
            buf.append(ch)
            if ch == quote:
                quote = None
        elif ch in ("'", '"'):
            quote = ch
            buf.append(ch)
        elif ch == ",":
            items.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    if buf:
        items.append("".join(buf).strip())
    return [_parse_scalar(item) for item in items if item]


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    """Parse a subset of YAML frontmatter using only the Python stdlib.

    Supports scalar values (str, int, float, bool, null), inline lists
    (``[a, b]``), and block lists (``- item``).
    """
    match = _FRONTMATTER_RE.match(text)
    if not match:
        return {}, text

    fm_text = match.group(1)
    body = text[match.end() :]
    data: dict[str, Any] = {}
    current_list_key: str | None = None

    for raw_line in fm_text.splitlines():
        line = raw_line.rstrip()
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        if stripped.startswith("- "):
            if current_list_key is not None:
                data.setdefault(current_list_key, []).append(
                    _parse_scalar(stripped[2:])
                )
            continue

        if ":" in line:
            key, val = line.split(":", 1)
            key = key.strip()
            val = val.strip()
            if not val:
                data[key] = []
                current_list_key = key
            else:
                data[key] = _parse_scalar(val)
                current_list_key = None

    return data, body


def _coerce_phase_number(value: Any, path: Path) -> int:
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.strip().isdigit():
        return int(value.strip())
    match = re.search(r"phase-(\d+)", path.name)
    if match:
        return int(match.group(1))
    raise ValueError(f"Cannot determine phase number for {path}")


def _coerce_list(value: Any) -> list[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def load_prompt(path: Path) -> PhasePrompt:
    """Load a single phase prompt Markdown file."""
    raw = path.read_text(encoding="utf-8")
    fm, body = parse_frontmatter(raw)
    phase = _coerce_phase_number(fm.get("phase"), path)
    title = str(fm.get("title") or path.stem)
    slug = str(fm.get("slug") or path.stem)
    depends_on = _coerce_list(fm.get("depends_on"))
    outputs = [str(item) for item in _coerce_list(fm.get("outputs"))]
    return PhasePrompt(
        phase=phase,
        title=title,
        slug=slug,
        depends_on=depends_on,
        outputs=outputs,
        path=path,
        frontmatter=fm,
        body=body,
        raw=raw,
    )


def discover_prompts(prompts_dir: Path | None = None) -> list[PhasePrompt]:
    """Discover and load all ``phase-*.md`` files sorted by phase number."""
    target_dir = Path(prompts_dir) if prompts_dir else default_prompts_dir()
    if not target_dir.is_dir():
        raise FileNotFoundError(f"Prompts directory not found: {target_dir}")
    prompts = [load_prompt(path) for path in sorted(target_dir.glob("phase-*.md"))]
    prompts.sort(key=lambda p: (p.phase, p.path.name))
    return prompts


def get_prompt(phase: int | str, prompts_dir: Path | None = None) -> PhasePrompt:
    """Look up a prompt by phase number, slug, or filename stem."""
    prompts = discover_prompts(prompts_dir)
    key = str(phase).strip()
    if key.isdigit():
        num = int(key)
        for prompt in prompts:
            if prompt.phase == num:
                return prompt
    key_lower = key.lower()
    for prompt in prompts:
        if prompt.slug.lower() == key_lower or prompt.path.stem.lower() == key_lower:
            return prompt
    raise KeyError(f"Phase prompt not found for selector: {phase!r}")


def render_prompt(
    prompt: PhasePrompt,
    *,
    channel_name: str,
    channel_link: str,
    your_niche: str,
    handoff_notes: str | None = None,
    include_frontmatter: bool = False,
) -> str:
    """Render a phase prompt by substituting placeholders and optional handoff notes."""
    template_text = prompt.raw if include_frontmatter else prompt.body
    rendered = (
        template_text.replace("{{CHANNEL_NAME}}", channel_name)
        .replace("{{CHANNEL_LINK}}", channel_link)
        .replace("{{YOUR_NICHE}}", your_niche)
    )
    if handoff_notes and handoff_notes.strip():
        notes = handoff_notes.strip()
        if "{{HANDOFF_NOTES}}" in rendered:
            rendered = rendered.replace("{{HANDOFF_NOTES}}", notes)
        else:
            rendered = (
                f"{rendered.rstrip()}\n\n"
                f"---\n\n"
                f"## Previous Phase Handoff Notes\n\n"
                f"{notes}\n"
            )
    return rendered


def validate_prompts(prompts_dir: Path | None = None) -> list[str]:
    """Validate all phase prompt files and return a list of error messages."""
    errors: list[str] = []
    target_dir = Path(prompts_dir) if prompts_dir else default_prompts_dir()
    if not target_dir.is_dir():
        return [f"Prompts directory not found: {target_dir}"]

    files = sorted(target_dir.glob("phase-*.md"))
    if not files:
        return [f"No phase-*.md files found in {target_dir}"]

    seen_phases: dict[int, Path] = {}
    for path in files:
        try:
            prompt = load_prompt(path)
        except Exception as exc:
            errors.append(f"{path.name}: failed to parse ({exc})")
            continue

        for req_key in REQUIRED_FRONTMATTER_KEYS:
            if req_key not in prompt.frontmatter:
                errors.append(f"{path.name}: missing frontmatter key '{req_key}'")

        if prompt.phase in seen_phases:
            errors.append(
                f"{path.name}: duplicate phase number {prompt.phase} "
                f"(already used by {seen_phases[prompt.phase].name})"
            )
        else:
            seen_phases[prompt.phase] = path

        if not prompt.body.strip():
            errors.append(f"{path.name}: prompt body is empty")

        for placeholder in REQUIRED_PLACEHOLDERS:
            if placeholder not in prompt.body:
                errors.append(f"{path.name}: missing placeholder {placeholder}")

    return errors
