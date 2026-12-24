# Upgrade Log (`yt-channel-cloner`)

Append-only log of verified feature upgrades, real-world channel stress tests, and skill packaging improvements.

## v2.0.0 — 2026-12-24
**Trigger:** Real-world dual-channel stress test (`@veritasium` 16:9 Long-Form + `@zackdfilms` 9:16 3D CGI Shorts) and 2026 Universal Agent Skills ecosystem audit.

### Key Fixes & Features Shipped
- **Agent Skills (`agentskills.io`) ZIP Packaging Fix:** Updated `scripts/build_skill_zip.py` and `skill/scripts/package_generated_skill.py` to wrap archives in a single top-level `<skill-name>/` folder (fixes loose-root and double-nested ZIP validation errors in Claude Skills and Gemini Skills), enforce Gemini's `< 100 MB` limit, and strip unsupported binary media extensions.
- **Dual-Track Format Split & Maturity Filtering:** Upgraded `SKILL.md` and `skill/scripts/analyze_channel.py` to separate `longform_16x9` (`/videos`) and `shorts_9x16` (`/shorts`), exclude `AD -` promo clips, classify recent uploads (`< 7d` Shorts / `< 14d` Long-Form) as `RAMPING` instead of false flops, and compute age-normalized Views-Per-Day (`VPD`).
- **Letterbox-Cropped Hex & High-Sat Accent Extraction:** Added automatic 4:3 `hqdefault.jpg` letterbox bar cropping and an HSV high-saturation pass in `analyze_channel.py` so `<1%` signature accents (e.g., crimson underlines) are captured accurately.
- **Two Real Worked Channel-Clone Skills Added:**
  - `examples/veritasium-style-video-creator/SKILL.md` (16:9 Long-Form Science/Documentary)
  - `examples/zackdfilms-style-video-creator/SKILL.md` (9:16 3D CGI Shorts with UI safe-zone math and causal ABT spine)
- **Updated Platform Guides:** Updated `README.md` for Dec 2026 platforms (**Gemini Skills**, **Claude Skills / Claude Code**, **ChatGPT Skills / Plugins & Projects** with 8,000-char instruction guidance).
