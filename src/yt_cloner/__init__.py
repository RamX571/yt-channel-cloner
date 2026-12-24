"""yt-channel-cloner: 10-phase YouTube channel reverse-engineering CLI."""

__version__ = "0.1.0"

from .prompts import (
    PhasePrompt,
    discover_prompts,
    get_prompt,
    parse_frontmatter,
    render_prompt,
    validate_prompts,
)

__all__ = [
    "__version__",
    "PhasePrompt",
    "discover_prompts",
    "get_prompt",
    "parse_frontmatter",
    "render_prompt",
    "validate_prompts",
]
