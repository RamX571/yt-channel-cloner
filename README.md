# yt-channel-cloner

**Universal AI Skill (`SKILL.md` + `yt-channel-cloner-skill.zip`) & 10-Phase YouTube Channel Reverse-Engineering System** — give any YouTube channel link to analyze its views, outliers, hooks, retention, and frame-by-frame visuals, **automatically generate a reusable Channel-Clone Video-Creator Skill (`SKILL.md` + `.zip`)**, and produce original end-to-end videos (topic research, packaging, script, visual storyboard, production/render spec, and publishing kit) in that exact style.

> Copy the **rules, pacing, visual grammar, and retention craft** — never the creator's exact scripts, footage, thumbnails, or likenesses.

---

## Download & Install as an AI Skill (Gemini · Claude · ChatGPT)

| Package | Best For | Direct Download |
| --- | --- | --- |
| **`yt-channel-cloner-skill.zip`** *(Recommended)* | Full multi-file Skill bundle (`SKILL.md` + all 10 phase guides + visual analysis SOP + skill generator + video pipeline + templates + scripts) | [⬇️ Download `yt-channel-cloner-skill.zip`](https://github.com/RamX571/yt-channel-cloner/raw/main/yt-channel-cloner-skill.zip) |
| **`SKILL.md`** *(Single-File)* | Quick single-file upload or direct paste into system instructions / Custom GPTs | [⬇️ Download `SKILL.md`](https://raw.githubusercontent.com/RamX571/yt-channel-cloner/main/SKILL.md) |

### How to Upload (2026 Agent Skills Standard — `agentskills.io`)

`yt-channel-cloner-skill.zip` is packaged with a **single top-level `yt-channel-cloner/` folder** (never loose files, never double-nested), valid lowercase-hyphen YAML frontmatter, and zero unsupported binary media so it imports cleanly across platforms:

- **Google Gemini (Gemini Skills):**
  1. Download [`yt-channel-cloner-skill.zip`](https://github.com/RamX571/yt-channel-cloner/raw/main/yt-channel-cloner-skill.zip).
  2. Open **Gemini → Customize → Skills**, upload `yt-channel-cloner-skill.zip`, and enable it.
  3. Paste any YouTube channel URL and ask: *"Analyze this channel, create a video-creator skill for its style, and produce my first video."*
- **Claude (Claude Skills / Claude Code / Projects):**
  1. Download [`yt-channel-cloner-skill.zip`](https://github.com/RamX571/yt-channel-cloner/raw/main/yt-channel-cloner-skill.zip).
  2. Upload the `.zip` via **Claude → Customize → Skills** (with *Code execution and file creation* enabled) or extract `yt-channel-cloner/` into `~/.claude/skills/` for Claude Code.
  3. Share a YouTube channel URL to launch the full 3-stage pipeline.
- **ChatGPT (Skills / Projects / Plugins):**
  1. Download [`SKILL.md`](https://raw.githubusercontent.com/RamX571/yt-channel-cloner/main/SKILL.md) and [`yt-channel-cloner-skill.zip`](https://github.com/RamX571/yt-channel-cloner/raw/main/yt-channel-cloner-skill.zip).
  2. Upload `yt-channel-cloner/` into `.agents/skills/` (Codex / ChatGPT Skills) or paste a condensed summary of `SKILL.md` into **ChatGPT Project Instructions** (`<= 8,000` chars) and upload `SKILL.md` + `references/` to Project Files.

### Real Worked Channel-Clone Skill Examples (Stress-Tested v2.0)

- **16:9 Long-Form Science/Documentary:** [`examples/veritasium-style-video-creator/SKILL.md`](examples/veritasium-style-video-creator/SKILL.md) (modeled on `@veritasium`)
- **9:16 3D CGI Shorts:** [`examples/zackdfilms-style-video-creator/SKILL.md`](examples/zackdfilms-style-video-creator/SKILL.md) (modeled on `@zackdfilms`)
- **Feature Backlog & Changelog:** [`ROADMAP.md`](ROADMAP.md) · [`UPGRADE_LOG.md`](UPGRADE_LOG.md)

---

## How the 3-Stage Channel-to-Skill-to-Video Pipeline Works

```mermaid
flowchart LR
    U["YouTube Channel URL<br/>(+ Optional Niche & Language)"] --> S1["Stage 1: Deep Analysis<br/>Views, Outliers, 10 Phases<br/>& Frame-by-Frame Visuals"]
    S1 --> S2["Stage 2: Auto-Generate Skill<br/>&lt;channel&gt;-video-creator<br/>(SKILL.md + .zip)"]
    S2 --> S3["Stage 3: End-to-End Video<br/>Topic Research → Packaging →<br/>Hook → Script → Storyboard → Kit"]
```

1. **Stage 1 — Forensic Channel & Visual Analysis:** Pulls recent long-form & Shorts data, calculates median views and outlier scores (top outliers vs. flops), inspects actual thumbnails and video frames (shot types, cuts/min, hex color palette, lighting, caption typography, on-screen graphics, music/SFX), and synthesizes all 10 layers into a verified **Channel DNA Master Blueprint**.
2. **Stage 2 — Channel-Clone Video-Creator Skill Generator:** Automatically compiles that Channel DNA into a brand-new, upload-ready **`<channel-slug>-video-creator`** skill (`SKILL.md` + `references/` + `<channel-slug>-video-creator-skill.zip`) tailored to that channel's exact craft.
3. **Stage 3 — Original Video Creation (Using the Generated Skill):** Runs live verified **Topic Research** → scores 10 outlier ideas → generates **Titles & Thumbnail Blueprint/Prompts** → **0–60s (or 0–3s Shorts) Hook & Retention Beat-Map** → **Full Voiceover Script** → **Scene-by-Scene Visual Storyboard, AI Image/Video Prompts & Editing/Render Spec** → **Publishing Kit**.

---

## Table of Contents

- [Download & Install as an AI Skill (Gemini · Claude · ChatGPT)](#download--install-as-an-ai-skill-gemini--claude--chatgpt)
- [How the 3-Stage Channel-to-Skill-to-Video Pipeline Works](#how-the-3-stage-channel-to-skill-to-video-pipeline-works)
- [The 10-Phase Pipeline](#the-10-phase-pipeline)
- [Honesty Rules & Evidence Tags](#honesty-rules--evidence-tags)
- [Quickstart: Prompt-Only Use](#quickstart-prompt-only-use)
- [Quickstart: `yt-cloner` CLI](#quickstart-yt-cloner-cli)
- [CLI Command Reference](#cli-command-reference)
- [Repository Structure](#repository-structure)
- [Handbook Design System](#handbook-design-system)
- [Development & Rebuilding the Skill ZIP](#development--rebuilding-the-skill-zip)
- [License](#license)

---

## The 10-Phase Pipeline

Each phase breaks down one distinct layer of a YouTube channel. Phases can be run **standalone** in a fresh chat or **chained** by passing a `<= 250-word` **Phase Handoff Notes** block from earlier phases so downstream phases reuse verified numbers instead of re-fetching everything.

| Phase | Name | Focus | Prompt Template |
| :---: | --- | --- | --- |
| 1 | **Strategy & Positioning** | Niche funnel, ICP personas, emotional payoff, content pillars, TAM, competitors, moat, history, business model & risks | [`prompts/phase-01-strategy-and-positioning.md`](prompts/phase-01-strategy-and-positioning.md) |
| 2 | **Idea Engine** | Outlier analysis, format families & lifecycles, template + twist slots, Idea DNA, sources, demand, scoring rubric & backlog | [`prompts/phase-02-idea-engine.md`](prompts/phase-02-idea-engine.md) |
| 3 | **Packaging (Titles + Thumbnails)** | Title formulas, word-level mechanics, curiosity gaps, thumbnail composition/color/faces/text, A/B tests & title-thumbnail teamwork | [`prompts/phase-03-packaging-titles-thumbnails.md`](prompts/phase-03-packaging-titles-thumbnails.md) |
| 4 | **Hook (0–60s)** | Second-by-second opening anatomy, promise delivery, visual/audio resets, open loops & retention triggers | [`prompts/phase-04-hook-0-60s.md`](prompts/phase-04-hook-0-60s.md) |
| 5 | **Story & Retention Engineering** | Arc structure, pacing, stakes escalation, pattern interrupts, payoff loops & anti-drop-off mechanics | [`prompts/phase-05-story-and-retention-engineering.md`](prompts/phase-05-story-and-retention-engineering.md) |
| 6 | **Scripting & Voice** | Reading level, rhythm, catchphrases, host persona, dialogue density, transitions & narrative rules | [`prompts/phase-06-scripting-and-voice.md`](prompts/phase-06-scripting-and-voice.md) |
| 7 | **Production & Visual Language** | Cut rate, framing, lighting, sound design, music/BPM sync, graphics, SFX & visual identity | [`prompts/phase-07-production-and-visual-language.md`](prompts/phase-07-production-and-visual-language.md) |
| 8 | **Psychology** | Cognitive biases, emotional arcs, curiosity/completion drives, social proof & viewer reward loops | [`prompts/phase-08-psychology.md`](prompts/phase-08-psychology.md) |
| 9 | **Distribution** | Browse vs. search vs. suggested, upload cadence, Shorts funnel, localization/dubbing, cross-platform & community loops | [`prompts/phase-09-distribution.md`](prompts/phase-09-distribution.md) |
| 10 | **Brand** | Visual/verbal identity, trust contract, moat, ecosystem/products, community language & long-term defensibility | [`prompts/phase-10-brand.md`](prompts/phase-10-brand.md) |

See [`prompts/README.md`](prompts/README.md) for the full dependency graph and handoff-chaining workflow.

---

## Honesty Rules & Evidence Tags

Every phase prompt and skill workflow enforces strict research hygiene so breakdowns remain trustworthy and verifiable:

1. **Never invent a number or quote.** Cite the source and date next to every metric (e.g., `VidIQ, 01 Dec 2026`). If data cannot be found, write `Not found` and note what was tried.
2. **Treat creator statements as claims until verified.** Test self-reported processes against observed data whenever possible.
3. **Prefer repeating patterns over one-offs.** State how many videos support each rule (e.g., *"seen in 31 of 50 videos"*).
4. **Normalize view comparisons.** Compare videos inside similar time windows or use outlier scores (`views ÷ channel median`).
5. **Log partial data openly.** Report failed tools or missing fields in a **Data notes** box rather than guessing.

Every finding carries one of **4 color-coded evidence tags**:

| Tag | Color | Hex | Meaning |
| --- | --- | --- | --- |
| **`[FACT]`** | 🟢 Green | `#16A34A` | Verified data from a tool, official/public source, or your own direct count on fetched data |
| **`[ESTIMATE]`** | 🔵 Blue | `#2563EB` | Calculated or estimated value — always shows the method and gives a range |
| **`[CLAIM]`** | 🟠 Amber | `#D97706` | Something a person said (creator, staff, interview, article) — cites who, where, and when |
| **`[OUR READ]`** | 🟣 Purple | `#7C3AED` | Analyst interpretation of an observed pattern |

---

## Quickstart: Prompt-Only Use

1. Open any template in [`prompts/`](prompts/), starting with [`phase-01-strategy-and-positioning.md`](prompts/phase-01-strategy-and-positioning.md).
2. Replace `{{CHANNEL_NAME}}`, `{{CHANNEL_LINK}}`, and `{{YOUR_NICHE}}`.
3. Paste into your AI chat to generate the A4 handbook, `<= 250-word` **Phase Handoff Notes**, and verification checklist.

---

## Quickstart: `yt-cloner` CLI

The `yt-cloner` CLI runs on **Python >= 3.10** with **zero required runtime dependencies** (stdlib core). Optional extras enable live YouTube metadata fetching (`yt-dlp`), PDF export (`weasyprint`), and development tests (`pytest`).

```bash
git clone https://github.com/RamX571/yt-channel-cloner.git
cd yt-channel-cloner

# Core CLI (stdlib only)
pip install -e .

# Optional extras
pip install -e ".[fetch]"    # adds yt-dlp for public YouTube metadata & thumbnail URLs
pip install -e ".[pdf]"      # adds weasyprint for HTML -> PDF handbook export
pip install -e ".[dev]"      # adds pytest for running the test suite
```

### Typical CLI Workflow

```bash
yt-cloner list-phases
yt-cloner validate
yt-cloner init-workspace --dir workspace/veritasium --channel "Veritasium" --url "https://www.youtube.com/@veritasium" --niche "science explainers"
yt-cloner render-all --channel "Veritasium" --url "https://www.youtube.com/@veritasium" --niche "science explainers" --out workspace/veritasium/prompts
```

---

## CLI Command Reference

| Command | Purpose |
| --- | --- |
| `yt-cloner list-phases` | Lists all 10 phases discovered from `prompts/phase-*.md` with dependencies. |
| `yt-cloner render-prompt` | Renders a single phase prompt template with placeholders and optional handoff notes injected. |
| `yt-cloner render-all` | Renders all 10 phase prompt templates into a target directory. |
| `yt-cloner init-workspace` | Scaffolds a channel research workspace directory. |
| `yt-cloner fetch` | Fetches public YouTube channel metadata, video list, and thumbnail URLs via `yt-dlp` (optional `.[fetch]` extra). |
| `yt-cloner render-handbook` | Renders [`templates/handbook.html`](templates/handbook.html) with color-coded evidence tags (optional PDF export via `.[pdf]` extra). |
| `yt-cloner validate` | Checks all prompt templates for valid YAML frontmatter, placeholders, and consistency. |

---

## Repository Structure

```text
yt-channel-cloner/
├── SKILL.md                                           # Universal AI Skill entrypoint (Gemini, Claude, ChatGPT)
├── yt-channel-cloner-skill.zip                        # Ready-to-upload universal Skill ZIP bundle
├── skill/
│   ├── references/
│   │   ├── 01-10-phase-framework.md                   # 10-layer breakdown index & evidence rules
│   │   ├── 02-visual-and-video-analysis-protocol.md   # Frame-by-frame visual, shot, hex & audio analysis SOP
│   │   ├── 03-channel-skill-generator-spec.md         # Blueprint for generating <channel>-video-creator skills
│   │   └── 04-video-production-pipeline.md            # 6-step topic research -> script -> storyboard -> video SOP
│   ├── templates/
│   │   └── generated-channel-skill-template.md        # Skeleton SKILL.md for newly generated channel skills
│   └── scripts/
│       ├── analyze_channel.py                         # Public YouTube views/outliers/thumbnails analyzer
│       └── package_generated_skill.py                 # Packages any generated channel skill into a .zip
├── scripts/
│   └── build_skill_zip.py                             # Rebuilds yt-channel-cloner-skill.zip from repo sources
├── prompts/                                           # All 10 parameterized deep-research phase prompts
├── src/yt_cloner/                                     # Python CLI (`yt-cloner`)
├── templates/                                         # A4 handbook HTML, handoff notes & scoring rubric
├── tests/                                             # Unit tests (CI-validated)
└── .github/workflows/ci.yml                           # GitHub Actions CI
```

---

## Handbook Design System

The companion HTML template ([`templates/handbook.html`](templates/handbook.html)) follows a consistent magazine-style A4 layout:
- A4 portrait, white background, dark navy text, `#FF3D3D` primary accent
- Color-coded evidence badges (`[FACT]`, `[ESTIMATE]`, `[CLAIM]`, `[OUR READ]`)
- Print-to-PDF ready via WeasyPrint or browser **Ctrl+P / Cmd+P → Save as PDF → A4 → Background graphics ON**

---

## Development & Rebuilding the Skill ZIP

```bash
# Rebuild yt-channel-cloner-skill.zip after editing SKILL.md, references, prompts, or templates
python3 scripts/build_skill_zip.py

# Run test suite and validation
pip install -e ".[dev]"
pytest
yt-cloner validate
yt-cloner list-phases
```

Every push and pull request runs this suite automatically via [`.github/workflows/ci.yml`](.github/workflows/ci.yml) on Python 3.12.

---

## License

Released under the [MIT License](LICENSE).
