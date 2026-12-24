"""Zero-Auth YouTube RSS Feed & Chapter Timestamp Parser (P5).

Stdlib-only XML parser for:
- All uploads: https://www.youtube.com/feeds/videos.xml?channel_id=UC...
- Long-form track: https://www.youtube.com/feeds/videos.xml?playlist_id=UULF...
- Shorts track: https://www.youtube.com/feeds/videos.xml?playlist_id=UUSH...
- Livestreams track: https://www.youtube.com/feeds/videos.xml?playlist_id=UULV...

Parses Atom 1.0 + yt + media RSS namespaces and extracts validated YouTube
chapters (>=3 ascending timestamps starting at 0:00 with >=10s gap) without
clock-time or aspect-ratio false positives.
"""

from __future__ import annotations

import re
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from typing import Any

NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "yt": "http://www.youtube.com/xml/schemas/2015",
    "media": "http://search.yahoo.com/mrss/",
}

CHAPTER_LINE_START_RE = re.compile(
    r"""^(?:[\s\-\*\u2022]+|\s*\d+[.)]\s*)?"""
    r"""(?:[\(\[])?"""
    r"""(?P<ts>(?:(?P<h>\d{1,2}):)?(?P<m>\d{1,2}):(?P<s>[0-5]\d))"""
    r"""(?:[\)\]])?"""
    r"""(?![\d:]|\s*(?:AM|PM|am|pm|UTC|IST|EST|PST)\b)"""
    r"""[\s\-\u2013\u2014|:—–\.]*"""
    r"""(?P<title>[^\r\n]*)$""",
    re.MULTILINE,
)

CHAPTER_LINE_END_RE = re.compile(
    r"""^(?P<title>[^\r\n]+?)[\s\-\u2013\u2014|:—–]+"""
    r"""(?:[\(\[])?"""
    r"""(?P<ts>(?:(?P<h>\d{1,2}):)?(?P<m>\d{1,2}):(?P<s>[0-5]\d))"""
    r"""(?:[\)\]])?\s*$""",
    re.MULTILINE,
)


def build_rss_url(channel_id: str, track: str = "all") -> str:
    """Build zero-auth YouTube RSS URL for a 24-char UC... channel ID."""
    cid = channel_id.strip()
    if not re.fullmatch(r"UC[A-Za-z0-9_-]{22}", cid):
        raise ValueError(f"Expected 24-char UC... channel_id, got: {channel_id!r}")
    track_key = track.lower().strip()
    if track_key == "all":
        return f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}"
    prefix_map = {
        "longform": "UULF",
        "longform_16x9": "UULF",
        "shorts": "UUSH",
        "shorts_9x16": "UUSH",
        "live": "UULV",
        "uploads": "UU",
    }
    if track_key not in prefix_map:
        raise ValueError(f"Unsupported track {track!r}; choose from all, longform, shorts, live, uploads")
    playlist_id = prefix_map[track_key] + cid[2:]
    return f"https://www.youtube.com/feeds/videos.xml?playlist_id={playlist_id}"


def _extract_candidates(description: str, pattern: re.Pattern[str]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for m in pattern.finditer(description):
        h_raw = m.group("h")
        h = int(h_raw or 0)
        mins = int(m.group("m"))
        secs = int(m.group("s"))
        if h_raw is not None and mins >= 60:
            continue
        title = m.group("title").strip(" -\u2013\u2014|:")
        if not title:
            continue
        out.append(
            {
                "seconds": h * 3600 + mins * 60 + secs,
                "timestamp": m.group("ts"),
                "title": title,
            }
        )
    return out


def parse_chapters(description: str, *, min_chapters: int = 3, min_gap_sec: int = 10) -> dict[str, Any]:
    """Extract and validate YouTube video chapters from a video description."""
    for pattern in (CHAPTER_LINE_START_RE, CHAPTER_LINE_END_RE):
        candidates = _extract_candidates(description, pattern)
        if len(candidates) >= min_chapters and candidates[0]["seconds"] == 0:
            valid = True
            for i in range(1, len(candidates)):
                delta = candidates[i]["seconds"] - candidates[i - 1]["seconds"]
                if delta < min_gap_sec:
                    valid = False
                    break
            if valid:
                return {"valid_chapters": True, "chapters": candidates, "candidates": candidates}
    primary = _extract_candidates(description, CHAPTER_LINE_START_RE)
    return {"valid_chapters": False, "chapters": [], "candidates": primary}


def parse_rss_xml(xml_text: str) -> dict[str, Any]:
    """Parse a YouTube Atom RSS XML payload into structured channel & entry records."""
    root = ET.fromstring(xml_text)
    channel_title = (root.findtext("atom:title", default="", namespaces=NS) or "").strip()
    channel_id = (root.findtext("yt:channelId", default="", namespaces=NS) or "").strip()

    entries: list[dict[str, Any]] = []
    for entry in root.findall("atom:entry", NS):
        vid = (entry.findtext("yt:videoId", default="", namespaces=NS) or "").strip()
        title = (entry.findtext("atom:title", default="", namespaces=NS) or "").strip()
        published = (entry.findtext("atom:published", default="", namespaces=NS) or "").strip()
        updated = (entry.findtext("atom:updated", default="", namespaces=NS) or "").strip()

        link_el = entry.find("atom:link[@rel='alternate']", NS)
        url = link_el.attrib.get("href", "") if link_el is not None else ""
        is_short_url = "/shorts/" in url

        desc = entry.findtext("media:group/media:description", default="", namespaces=NS) or ""
        thumb_el = entry.find("media:group/media:thumbnail", NS)
        thumb_url = thumb_el.attrib.get("url", "") if thumb_el is not None else ""
        stats_el = entry.find("media:group/media:community/media:statistics", NS)
        views_raw = stats_el.attrib.get("views") if stats_el is not None else None
        views = int(views_raw) if views_raw and views_raw.isdigit() else None

        chapter_info = parse_chapters(desc)
        entries.append(
            {
                "video_id": vid,
                "title": title,
                "url": url,
                "inferred_format": "shorts_9x16" if is_short_url else "longform_16x9",
                "published": published,
                "updated": updated,
                "views": views,
                "thumbnail_url": thumb_url,
                "chapters": chapter_info["chapters"],
                "has_valid_chapters": chapter_info["valid_chapters"],
                "description_length": len(desc),
            }
        )

    return {
        "channel_id": channel_id,
        "channel_title": channel_title,
        "entry_count": len(entries),
        "entries": entries,
    }


def fetch_rss_feed(
    channel_id: str,
    *,
    track: str = "all",
    retries: int = 3,
    backoff_sec: float = 1.0,
    timeout: int = 15,
) -> dict[str, Any]:
    """Fetch and parse a YouTube RSS feed with exponential backoff on transient 404/5xx."""
    url = build_rss_url(channel_id, track=track)
    last_err: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0 (compatible; yt-channel-cloner/2.1)"},
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                xml_text = resp.read().decode("utf-8", errors="replace")
            parsed = parse_rss_xml(xml_text)
            parsed["feed_url"] = url
            parsed["track"] = track
            return parsed
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as exc:
            last_err = exc
            if attempt + 1 < retries:
                time.sleep(backoff_sec * (2**attempt))
    raise RuntimeError(f"Failed to fetch YouTube RSS feed {url} after {retries} attempts: {last_err}")
