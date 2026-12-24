#!/usr/bin/env python3
"""Optional helper script for yt-channel-cloner skill (v2.0).

Fetches public YouTube channel video statistics with MANDATORY dual-track
format splitting (Long-Form vs Shorts), minimum maturity filtering (RAMPING vs
matured uploads), age-normalized Views-Per-Day (VPD) velocity, thumbnail
downloads, and letterbox-cropped dominant + high-saturation accent hex colors.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import statistics
import subprocess
import sys
import urllib.request
from pathlib import Path


def _fetch_tab_with_ytdlp(tab_url: str, limit: int) -> list[dict]:
    cmd = [
        "yt-dlp",
        "--flat-playlist",
        "--dump-single-json",
        "--playlist-end",
        str(limit),
        tab_url,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(
            f"yt-dlp failed on {tab_url} (exit {proc.returncode}): {proc.stderr.strip()[:300]}"
        )
    data = json.loads(proc.stdout)
    entries = data.get("entries") or []
    videos: list[dict] = []
    for entry in entries:
        vid = entry.get("id")
        if not vid:
            continue
        views = entry.get("view_count")
        duration = entry.get("duration")
        upload_date = entry.get("upload_date")
        videos.append(
            {
                "id": vid,
                "title": entry.get("title") or "",
                "url": f"https://www.youtube.com/watch?v={vid}",
                "thumbnail_url": f"https://i.ytimg.com/vi/{vid}/maxresdefault.jpg",
                "views": int(views) if isinstance(views, (int, float)) else None,
                "duration_seconds": int(duration) if isinstance(duration, (int, float)) else None,
                "upload_date": upload_date,
            }
        )
    return videos


def _age_days(upload_date: str | None, today: dt.date) -> int | None:
    if not upload_date or len(upload_date) != 8:
        return None
    try:
        parsed = dt.date(int(upload_date[:4]), int(upload_date[4:6]), int(upload_date[6:8]))
        return max(1, (today - parsed).days)
    except ValueError:
        return None


def score_track(videos: list[dict], *, min_maturity_days: int, today: dt.date | None = None) -> dict:
    """Compute format-isolated median, outlier scores, VPD velocity, and maturity buckets."""
    today = today or dt.date.today()
    matured: list[dict] = []
    ramping: list[dict] = []

    for v in videos:
        # Filter out obvious ad-only or promo prefixes from core baseline
        title_upper = (v.get("title") or "").strip().upper()
        v["is_sponsored_promo"] = title_upper.startswith("AD -") or title_upper.startswith("AD:")
        age = _age_days(v.get("upload_date"), today)
        v["age_days"] = age
        if isinstance(v.get("views"), int) and age:
            v["views_per_day"] = round(v["views"] / age, 1)
        else:
            v["views_per_day"] = None

        if age is not None and age < min_maturity_days:
            v["maturity_status"] = "RAMPING"
            ramping.append(v)
        else:
            v["maturity_status"] = "MATURED"
            if not v["is_sponsored_promo"]:
                matured.append(v)

    baseline_pool = [v["views"] for v in matured if isinstance(v.get("views"), int)]
    if not baseline_pool:
        baseline_pool = [v["views"] for v in videos if isinstance(v.get("views"), int)]
    median_views = statistics.median(baseline_pool) if baseline_pool else 0

    for v in videos:
        if median_views > 0 and isinstance(v.get("views"), int):
            v["outlier_score"] = round(v["views"] / median_views, 2)
        else:
            v["outlier_score"] = None

    matured_scored = [v for v in matured if v.get("outlier_score") is not None]
    matured_desc = sorted(matured_scored, key=lambda x: x["outlier_score"], reverse=True)
    return {
        "video_count": len(videos),
        "matured_count": len(matured),
        "ramping_count": len(ramping),
        "min_maturity_days": min_maturity_days,
        "median_views": median_views,
        "top_outliers": matured_desc[:10],
        "bottom_flops": list(reversed(matured_desc[-5:])) if len(matured_desc) >= 5 else [],
        "ramping_videos": ramping,
        "videos": videos,
    }


def extract_palette_hex(image_path: Path) -> dict | None:
    """Auto-crop 4:3 letterbox bars and extract dominant + high-saturation accent hexes."""
    try:
        from PIL import Image  # type: ignore
    except ImportError:
        return None

    img = Image.open(image_path).convert("RGB")
    w, h = img.size
    pixels = img.load()

    # Auto-crop top/bottom solid black letterbox bars (common on 4:3 hqdefault.jpg)
    top = 0
    while top < h // 3:
        row_mean = sum(sum(pixels[x, top]) / 3 for x in range(0, w, max(1, w // 32))) / len(range(0, w, max(1, w // 32)))
        if row_mean >= 6:
            break
        top += 1
    bottom = h - 1
    while bottom > (2 * h) // 3:
        row_mean = sum(sum(pixels[x, bottom]) / 3 for x in range(0, w, max(1, w // 32))) / len(range(0, w, max(1, w // 32)))
        if row_mean >= 6:
            break
        bottom -= 1

    cropped = img.crop((0, top, w, max(top + 1, bottom + 1))).resize((160, 90))
    quantized = cropped.quantize(colors=5, method=Image.Quantize.MEDIANCUT).convert("RGB")
    dominant = [
        f"#{r:02X}{g:02X}{b:02X}"
        for _, (r, g, b) in sorted(quantized.getcolors(maxcolors=256) or [], reverse=True)[:5]
    ]

    # High-saturation accent pass (catches thin <1% crimson underlines/arrows)
    hsv = cropped.convert("HSV")
    accents: list[tuple[int, int, int]] = []
    for x in range(hsv.width):
        for y in range(hsv.height):
            _, s, v = hsv.getpixel((x, y))
            if s > 150 and v > 120:
                accents.append(cropped.getpixel((x, y)))
    accent_hex = None
    if accents:
        r = int(statistics.median([c[0] for c in accents]))
        g = int(statistics.median([c[1] for c in accents]))
        b = int(statistics.median([c[2] for c in accents]))
        accent_hex = f"#{r:02X}{g:02X}{b:02X}"

    return {"dominant_hex": dominant, "high_sat_accent_hex": accent_hex, "cropped_bars_px": [top, h - 1 - bottom]}


def download_thumbnails(videos: list[dict], out_dir: Path, count: int = 8) -> list[dict]:
    """Download thumbnails (maxresdefault -> hqdefault fallback) and sample hex palettes."""
    thumb_dir = out_dir / "thumbnails"
    thumb_dir.mkdir(parents=True, exist_ok=True)
    results: list[dict] = []
    for v in videos[:count]:
        dest = thumb_dir / f"{v['id']}.jpg"
        used_url = None
        for candidate in (
            v["thumbnail_url"],
            f"https://i.ytimg.com/vi/{v['id']}/hqdefault.jpg",
        ):
            try:
                req = urllib.request.Request(
                    candidate,
                    headers={"User-Agent": "Mozilla/5.0 (compatible; yt-channel-cloner/2.0)"},
                )
                with urllib.request.urlopen(req, timeout=15) as resp:
                    dest.write_bytes(resp.read())
                used_url = candidate
                break
            except Exception:
                continue
        if used_url:
            results.append(
                {
                    "id": v["id"],
                    "file": str(dest),
                    "source_url": used_url,
                    "palette": extract_palette_hex(dest),
                }
            )
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Dual-track (Long-Form + Shorts) YouTube channel analyzer with maturity filtering."
    )
    parser.add_argument("channel_url", help="YouTube channel URL or @handle")
    parser.add_argument("--limit", type=int, default=50, help="Videos per tab (default: 50)")
    parser.add_argument("--out", type=Path, default=Path("channel_analysis"), help="Output directory")
    parser.add_argument(
        "--download-thumbnails",
        action="store_true",
        help="Download top outlier thumbnails and extract letterbox-cropped hex palettes",
    )
    args = parser.parse_args(argv)

    base_url = args.channel_url.strip().rstrip("/")
    if base_url.startswith("@"):
        base_url = f"https://www.youtube.com/{base_url}"
    for suffix in ("/videos", "/shorts", "/featured", "/streams"):
        if base_url.endswith(suffix):
            base_url = base_url[: -len(suffix)]

    args.out.mkdir(parents=True, exist_ok=True)
    report: dict = {
        "channel_url": base_url,
        "scraped_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "ab_test_note": "Snapshot reflects live titles/thumbnails at scraped_at and may reflect active or completed YouTube Test & Compare A/B tests.",
        "data_notes": [],
    }

    for track_name, tab, maturity in (
        ("longform_16x9", "/videos", 14),
        ("shorts_9x16", "/shorts", 7),
    ):
        try:
            items = _fetch_tab_with_ytdlp(base_url + tab, limit=args.limit)
            track_summary = score_track(items, min_maturity_days=maturity)
            if args.download_thumbnails and track_summary["top_outliers"]:
                track_summary["thumbnail_palettes"] = download_thumbnails(
                    track_summary["top_outliers"], args.out / track_name, count=8
                )
            report[track_name] = track_summary
        except FileNotFoundError:
            print(
                "ERROR: yt-dlp is not installed. Install with `pip install yt-dlp` "
                "or use YouTube RSS / connected analytics tools.",
                file=sys.stderr,
            )
            return 1
        except Exception as exc:
            report["data_notes"].append(f"{track_name} fetch skipped/failed: {exc}")
            report[track_name] = None

    out_json = args.out / "channel_summary.json"
    out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved dual-track analysis to {out_json}")
    for key in ("longform_16x9", "shorts_9x16"):
        track = report.get(key)
        if track:
            print(
                f"  [{key}] {track['video_count']} videos "
                f"({track['matured_count']} matured, {track['ramping_count']} ramping) | "
                f"median={track['median_views']:,}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
