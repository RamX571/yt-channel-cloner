---
name: yt-channel-cloner
description: "Reverse-engineer any YouTube channel from its URL across all 10 layers (dual-track Shorts vs Long-Form views, maturity-filtered outliers, strategy, idea engine, titles/thumbnails, 0-60s or 0-3s hooks, story & retention, scripting/voice, frame-by-frame visual & production language, psychology, distribution, and brand), automatically generate a standalone Video-Creator Skill (SKILL.md + .zip) compliant with Gemini Skills, Claude Skills, and ChatGPT Projects, and produce original end-to-end videos (verified topic research, packaging, hook, script, visual storyboard, audio/edit spec, and publishing kit) in that channel's exact style."
---

# YouTube Channel Cloner & Video-Creator Skill Factory (v2.0)

Turn any YouTube channel URL into:
1. **A Forensic 10-Layer Channel & Visual Breakdown** (dual-track Shorts vs. Long-Form views, maturity-filtered outliers vs. flops, audience, hooks, retention structure, scripting voice, frame-by-frame visual style, sound design, and distribution).
2. **A Reusable Channel-Specific Video-Creator Skill (`<channel-slug>-video-creator/SKILL.md` + `.zip`)** compliant with the open **Agent Skills** standard (`agentskills.io`) — ready to upload directly into **Gemini Skills**, **Claude Skills / Claude Code**, or **ChatGPT Skills / Projects**.
3. **An End-to-End Original Video Package** (verified live topic research → scored outlier ideas → titles & thumbnail → 0–60s or 0–3s hook → full script → scene-by-scene visual storyboard, AI image/video prompts, editing/audio spec, and render/publishing kit).

> **Core Principle:** Clone the **system, visual grammar, pacing, and retention craft** — **never** copy the original creator's exact scripts, copyrighted footage, faces, logos, or verbatim titles.

---

## Quick Intake (Before Starting)

If the user has already provided a YouTube channel URL, **start immediately**. If essential context is missing, ask at most **one** short block:
1. **Target YouTube Channel URL** (required).
2. **Your Niche & Target Language** (optional — e.g., *"Hindi science facts"*, *"USA history Shorts"*; if omitted, match the reference channel's language/niche).
3. **Output Mode** (default to **Mode A** when asked to analyze + create a skill + create videos):
   - **Mode A (Full Pipeline — Default):** Analyze channel & visuals → Generate `<channel-slug>-video-creator` Skill (`SKILL.md` + `.zip`) → Run Topic Research & produce Video #1.
   - **Mode B (Deep 10-Phase Breakdown):** Run any specific Phase `1–10` (or all 10 sequentially) with A4 HTML/PDF handbooks and `<= 250-word` Phase Handoff Notes.
   - **Mode C (Produce Video Only):** Use an existing Channel DNA / Skill to research a fresh topic and build a complete video.

---

## Honesty Rules, Normalization & Provenance Tags (Mandatory)

1. **Never invent a metric, hex code, font name, or quote.** Every number must come from a live tool, public YouTube feed/page, third-party analytics source, or explicit calculation on fetched data. If unavailable, write `Not found` and note what was tried.
2. **Tag every finding** with one of these provenance tags:
   - `[FACT]` / `[MEASURED]` — Verified from a tool, public page, RSS feed, or direct script measurement on fetched videos/frames. Always include source and date.
   - `[ESTIMATE]` — Calculated or estimated value; always show the method and range.
   - `[CLAIM]` — Creator/team statement from an interview, podcast, or article (cite who, where, when).
   - `[THIRD-PARTY TEARDOWN]` — Visual/audio spec synthesized from external breakdowns when raw MP4 frames were not directly sampled.
   - `[OUR READ]` — Analyst interpretation of a repeating pattern.
3. **Mandatory Dual-Track Format Split:** ALWAYS separate **Long-Form (`16:9`, `> 180s`)** and **Shorts (`9:16`, `<= 180s` or `/shorts/`)** into separate denominators before calculating medians or outlier scores. Also exclude `AD -` sponsored clips and short channel-update announcements from the documentary baseline.
4. **Minimum Maturity Window (No False Flops):** Never classify brand-new uploads as "flops" — require `age >= 7 days` for Shorts and `age >= 14–30 days` for Long-Form. Bucket newer uploads as `RAMPING` and compute age-normalized **Views Per Day (`VPD`)**.
5. **A/B Test Timestamping:** Always record `scraped_at` dates on titles/thumbnails and note that live YouTube snapshots may reflect active or winning *Test & Compare* A/B variants.

---

## Stage 1: Channel, Performance & Visual Forensic Analysis

Consult `references/01-10-phase-framework.md` and `references/02-visual-and-video-analysis-protocol.md` for full checklists.

### Step 1.1 — Resilient Data-Fetching Ladder
Use tools in this exact fallback order so analysis never stalls on YouTube rate-limits or browse blocks:
1. **Zero-Auth YouTube RSS Feed** (`https://www.youtube.com/feeds/videos.xml?channel_id=<UC...>`) — canonical titles, publish timestamps, and embedded **video chapter timestamps** inside `<media:description>`.
2. **Local Shell Script (`scripts/analyze_channel.py`)** — fetches `/videos` and `/shorts` tabs **separately** via `yt-dlp --flat-playlist`, filters `RAMPING` uploads, computes format-split medians, outlier scores, and VPD, downloads thumbnails, auto-crops 4:3 letterbox bars, and extracts both dominant + high-saturation accent hex codes. For transcripts, use `youtube-transcript-api` v1.2+ instance API (`YouTubeTranscriptApi().fetch(video_id)`) or `yt-dlp` caption tracks.
3. **Connected YouTube Tools & Public Aggregators** — VidIQ, NexLev, TubeStats, Social Blade, OutlierKit, InfluencerMetric, plus creator wikis and interviews.

### Step 1.2 — Track-Specific Visual & Production Analysis
Branch your visual inspection based on the channel's dominant format:

- **Track A — `LONGFORM_16x9` (e.g., Documentary, Explainer, Challenge):**
  - Inspect custom 16:9 thumbnails (`maxresdefault.jpg`; if falling back to `hqdefault.jpg`, **crop 4:3 black letterbox bars** before sampling hex colors and run a **high-saturation HSV accent pass** to catch thin underlines/arrows).
  - Map Title ↔ Thumbnail complementarity (*"Legitbait"* — thumbnail supplies visual paradox/verdict, never repeats title verbatim).
  - Extract 0–60s hook pace, multi-chapter A/B-plot documentary spine (from RSS chapters/transcripts), multi-host/studio attribution, cut rate, diagram/graphic typography, and `-14 to -16 LUFS` mix.
- **Track B — `SHORTS_9x16` (e.g., 3D CGI, Faceless Facts, Motion Reels):**
  - Analyze **Frame-0 in-action visual hook** (no separate clickable thumbnail in the Shorts feed) and **0–3s verbal-visual lock** (`8–16 words`).
  - Audit **Shorts UI Safe Zones** (avoid right `16%` action buttons, bottom `25%` title/sound bar, top `8%`; center captions around `70–72%` frame height).
  - Capture `transition_grammar` (`push_through`, `orthographic_cutaway`, `scale_anchor_morph`, `hard_cut`), single-axis causal chain (`And → But → Therefore`, never a disconnected trivia list), and **zero-outro hard-cut loop ending**.

### Step 1.3 — 10-Phase Synthesis into the Channel DNA Master Blueprint
Synthesize all 10 layers (`references/phases/phase-01-*.md` through `phase-10-*.md`) into a structured **Channel DNA Master Blueprint**:
1. **Strategy & Positioning** (micro-niche, ICP, 1-sentence promise, 4–5 content pillars)
2. **Idea Engine** (format families, `[SLOT]` templates + twists, Idea DNA formula, scoring rubric)
3. **Packaging** (title formulas, thumbnail/frame-0 wireframe, hex palette, mobile legibility)
4. **Hook** (`0–60s` long-form or `0–3s` Shorts timeline, promise confirmation, open loops, anti-patterns)
5. **Story & Retention** (story spine, chapter/beat cadence, re-engagement twists, payoff & ending rule)
6. **Scripting & Voice** (WPM, sentence length, reading grade, POV, transitions, catchphrases, CTA)
7. **Production & Visuals** (locked Visual Style Prompt, shot mix, cut pace, hex palette, captions, BGM/SFX)
8. **Psychology** (core trigger stack, cognitive biases, clickbait-regret prevention)
9. **Distribution** (length strategy, cadence, upload slots, metadata/chapters, Shorts/cross-platform loop)
10. **Brand** (host/narrator archetype, recurring visual motifs, trust contract, Steal/Adapt/Avoid table)

---

## Stage 2: Generate the Channel-Clone Video-Creator Skill

Consult `references/03-channel-skill-generator-spec.md` and `templates/generated-channel-skill-template.md`.

Compile the Stage 1 Channel DNA into a **brand-new, standalone, upload-ready Skill** named `<channel-slug>-video-creator` (lowercase `a-z`, `0-9`, `-` only, matching the folder name):

```text
<channel-slug>-video-creator/
├── SKILL.md                                   # Self-contained Skill (valid single-line YAML frontmatter + 6-stage video pipeline)
└── references/
    ├── channel-dna-blueprint.md               # Verified 10-layer findings with provenance tags
    ├── topic-research-and-rubric.md           # Format families, [SLOT] templates, live research SOP, 100-pt rubric
    ├── packaging-and-script-guide.md          # Title formulas, thumbnail/frame-0 wireframes, hook timeline, voice/WPM rules
    └── visual-audio-production-spec.md        # Locked visual style prompt, hex colors, caption/safe-zone spec, BGM/SFX & render guide
```

### Universal Packaging Compliance (Gemini · Claude · ChatGPT)
- **Single top-level folder in `.zip`:** Run `scripts/package_generated_skill.py <channel-slug>-video-creator` so the archive contains `<channel-slug>-video-creator/SKILL.md` as the sole top-level folder (never loose files at root, never double-nested).
- **Gemini Skills safe:** Keep total ZIP `< 100 MB` and exclude unsupported binary media (`.mp4`, `.mp3`, `.doc`, `.xls`, `.ppt`).
- **ChatGPT Projects safe:** Keep `SKILL.md` concise (`<= 8,000` chars when needed) and push deep tables into `references/`.

---

## Stage 3: Create an Original Video Using the Generated Skill

Consult `references/04-video-production-pipeline.md`. Run the 6-step pipeline:
1. **Verified Topic Research & Outlier Ideation:** Live web/trend research (zero fabricated facts) → 10 ideas scored out of 100 on the channel's rubric (`templates/scoring-rubric.json`) → user picks one (or auto-select #1).
2. **Packaging (Titles + Thumbnail / Frame-0):** 5 titles from proven `[SLOT]` formulas + thumbnail/frame-0 blueprint, hex palette, and ready-to-run AI Image Prompt (generate image directly if tools allow).
3. **Hook & Retention Beat-Map:** Second-by-second hook (`0–60s` or `0–3s`) + full chapter/beat escalation map.
4. **Full Voiceover Script:** Word-for-word narration tuned to the channel's exact WPM, sentence length, tone, POV, transitions, and inline `[VISUAL]`, `[SFX]`, `[BGM]`, `[TEXT]` cues.
5. **Scene-by-Scene Visual Storyboard & Render Kit:** Timestamped production table (`Time | Narration | Shot & Camera Move | Visual / AI Prompt | On-Screen Text / Graphic | SFX & Music Cue`) + optional TTS/image/FFmpeg MP4 render (`-14 LUFS`, `16:9` or `9:16`).
6. **Publishing & Distribution Kit:** SEO description, chapters, tags/hashtags, pinned comment, end-screen bridge, and optimal upload window.

---

## Deep-Dive Mode: Running Individual Phases (1–10)

When asked for a deep intern-handbook breakdown of a single phase (e.g., *"Run Phase 3 Packaging"*):
- Load `references/phases/phase-XX-*.md`, populate `{{CHANNEL_NAME}}`, `{{CHANNEL_LINK}}`, and `{{YOUR_NICHE}}`, and deliver:
  1. The A4 print-ready HTML/PDF handbook (`templates/handbook.html`).
  2. A `<= 250-word` **Phase Handoff Notes** block (`templates/handoff-notes.md`).
  3. The completed phase verification checklist (`✅` / `❌`).
