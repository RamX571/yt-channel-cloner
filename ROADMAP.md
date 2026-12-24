# yt-channel-cloner Roadmap (Prioritized Feature Backlog)

Maintained by the continuous Researcher & Upgrade workflow. Features are ranked by real-world impact on channel reverse-engineering accuracy and universal AI skill generation.

| Priority | Status | Feature | Scope & Acceptance Criteria |
| :---: | :---: | --- | --- |
| **P1** | ✅ Shipped (v2.0) | **Dual-Track Format Split & Maturity Filtering** | Fetch `/videos` and `/shorts` separately; enforce `>=7d` (Shorts) and `>=14-30d` (Long-Form) maturity windows; bucket newer uploads as `RAMPING` with Views-Per-Day (`VPD`). |
| **P2** | ✅ Shipped (v2.0) | **Universal Agent Skills Packaging (`agentskills.io`)** | Single top-level `<skill-name>/` folder inside `.zip`; strict lowercase-hyphen validation; Gemini `<100MB` + banned-extension stripping; worked examples (`@veritasium`, `@zackdfilms`). |
| **P3** | ✅ Shipped (v2.0) | **Letterbox-Cropped Thumbnail Hex + High-Sat Accent Extractor** | Auto-crop 4:3 `hqdefault.jpg` black bars + HSV high-saturation accent pass to preserve `<1%` signature underlines/arrows. |
| **P4** | ✅ Shipped (v2.1) | **Canonical `channel_dna.json` Schema + Validator** | Versioned JSON Schema (`v1`) as the single intermediate representation compiling into Universal, Gemini, Claude, and ChatGPT Project (`<=8,000` char) skill bundles. |
| **P5** | ✅ Shipped (v2.1) | **YouTube RSS Chapter & Metadata Parser (`rss_fetcher.py`)** | Zero-auth XML parser for `https://www.youtube.com/feeds/videos.xml?channel_id=...` extracting canonical titles, publish dates, and embedded 8–13 documentary chapter timestamps. |
| **P6** | 🔜 Next | **Resilient Transcript Ingestion + WPM/Readability Analyzer** | `youtube-transcript-api` v1.2+ instance API (`YouTubeTranscriptApi().fetch()`) + `yt-dlp` VTT dedup; computes hook vs. body WPM, sentence-length variance, Flesch-Kincaid grade, and open-loop density. |
| **P7** | 🔜 Next | **Automated Thumbnail Contact-Sheet Generator** | Stitch top-10 outlier vs. bottom-5 flop thumbnails into a labeled high-res `.jpg` comparison grid for instant visual review. |
| **P8** | 📋 Planned | **Title & Hook `[SLOT]` Pattern Miner** | Cluster top-outlier titles and first-15s hooks into reusable parameterized templates with frequency and outlier lift metrics. |
| **P9** | 📋 Planned | **Multi-Channel Competitor Gap Matrix** | Compare 2–5 channel URLs side-by-side on cadence, format mix, WPM, packaging, and underserved topic whitespaces. |
| **P10** | 📋 Planned | **Multi-Platform Adaptation Compiler (YouTube / IG Reels / TikTok / FB)** | Auto-emit platform-specific duration ceilings, safe-zone overlays, caption styles, and cross-posting checklists inside generated skills. |
