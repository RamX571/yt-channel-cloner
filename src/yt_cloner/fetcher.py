"""Public YouTube channel metadata and thumbnail URL fetcher (optional yt-dlp)."""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import re
from typing import Any
from urllib.parse import urlparse

_HANDLE_RE = re.compile(r"^@[A-Za-z0-9._-]+$")


def normalize_channel_url(target: str) -> str:
    """Normalize a YouTube ``@handle`` or channel URL into a videos listing URL."""
    cleaned = target.strip()
    if not cleaned:
        raise ValueError("Channel handle or URL must not be empty.")

    if _HANDLE_RE.match(cleaned):
        return f"https://www.youtube.com/{cleaned}/videos"

    if cleaned.startswith(("http://", "https://")):
        parsed = urlparse(cleaned)
        host = parsed.netloc.lower()
        if "youtube.com" not in host and "youtu.be" not in host:
            raise ValueError(f"Not a recognized YouTube URL: {cleaned}")
        path = parsed.path.rstrip("/")
        if path.endswith(("/videos", "/shorts", "/streams", "/playlists")):
            return f"https://{parsed.netloc}{path}"
        return f"https://{parsed.netloc}{path}/videos"

    # Bare channel name or handle without leading @
    if "/" not in cleaned and " " not in cleaned:
        return f"https://www.youtube.com/@{cleaned}/videos"

    raise ValueError(
        f"Unrecognized channel target: {cleaned!r}. "
        "Use an @handle (e.g. @veritasium) or a full https://www.youtube.com/... URL."
    )


def _best_thumbnail_url(entry: dict[str, Any]) -> str | None:
    video_id = entry.get("id")
    if isinstance(video_id, str) and re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        return f"https://i.ytimg.com/vi/{video_id}/maxresdefault.jpg"
    thumbs = entry.get("thumbnails")
    if isinstance(thumbs, list) and thumbs:
        last = thumbs[-1]
        if isinstance(last, dict) and last.get("url"):
            return str(last["url"])
    if entry.get("thumbnail"):
        return str(entry["thumbnail"])
    return None


def _install_instructions() -> str:
    return (
        "yt-dlp is not installed, so automatic channel fetching is unavailable.\n"
        "Install the optional fetch extra:\n"
        '  pip install "yt-channel-cloner[fetch]"\n'
        "or directly:\n"
        "  pip install yt-dlp\n\n"
        "Manual fallback: copy the channel's About stats and top video titles/URLs/views "
        "into your workspace research notes (or save them as JSON for render-handbook)."
    )


def fetch_channel(target: str, *, max_videos: int = 30) -> dict[str, Any]:
    """Fetch public channel metadata, recent video list, and maxres thumbnail URLs.

    Requires the optional ``yt-dlp`` dependency. Raises ``RuntimeError`` with
    clear installation and manual fallback instructions if ``yt-dlp`` is missing.
    """
    if max_videos < 1:
        raise ValueError("max_videos must be at least 1.")

    url = normalize_channel_url(target)

    try:
        import yt_dlp  # type: ignore[import-not-found]
    except ImportError as exc:
        raise RuntimeError(_install_instructions()) from exc

    ydl_opts: dict[str, Any] = {
        "extract_flat": True,
        "quiet": True,
        "no_warnings": True,
        "playlistend": max_videos,
        "skip_download": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)

    if not isinstance(info, dict):
        raise RuntimeError(f"Could not extract channel metadata from {url}")

    entries = info.get("entries") or []
    videos: list[dict[str, Any]] = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        video_id = entry.get("id")
        video_url = entry.get("url")
        if video_id and (not video_url or not str(video_url).startswith("http")):
            video_url = f"https://www.youtube.com/watch?v={video_id}"
        videos.append(
            {
                "id": video_id,
                "title": entry.get("title"),
                "url": video_url,
                "duration_seconds": entry.get("duration"),
                "view_count": entry.get("view_count"),
                "upload_date": entry.get("upload_date"),
                "thumbnail_maxres_url": _best_thumbnail_url(entry),
            }
        )

    return {
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "source_url": url,
        "channel_id": info.get("channel_id") or info.get("id"),
        "channel_name": info.get("channel") or info.get("uploader") or info.get("title"),
        "channel_url": info.get("channel_url") or info.get("uploader_url") or url,
        "uploader_id": info.get("uploader_id"),
        "subscriber_count": info.get("channel_follower_count"),
        "description": info.get("description"),
        "video_count_fetched": len(videos),
        "videos": videos,
    }


def save_channel_data(data: dict[str, Any], out_path: Path) -> Path:
    """Write fetched channel metadata dictionary to a UTF-8 JSON file."""
    path = Path(out_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path
