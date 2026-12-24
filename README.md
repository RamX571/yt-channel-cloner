# yt-channel-cloner

**A 10-Phase YouTube Channel Cloning & Reverse-Engineering System** — structured deep-research prompts, evidence-tagging standards, A4 print-to-PDF handbook templates, and a lightweight Python CLI (`yt-cloner`) for systematically dissecting any YouTube channel layer by layer.

> Copy the **rules**, never the creator's exact titles, footage, thumbnails, or wording. Every phase turns a top channel's craft into repeatable SOPs, checklists, and worked examples adapted to your own niche.

---

## Table of Contents

- [The 10-Phase Pipeline](#the-10-phase-pipeline)
- [Honesty Rules & Evidence Tags](#honesty-rules--evidence-tags)
- [Quickstart: Prompt-Only Use](#quickstart-prompt-only-use)
- [Quickstart: `yt-cloner` CLI](#quickstart-yt-cloner-cli)
- [CLI Command Reference](#cli-command-reference)
- [Repository Structure](#repository-structure)
- [Handbook Design System](#handbook-design-system)
- [Roadmap](#roadmap)
- [License](#license)

---

## The 10-Phase Pipeline

Each phase breaks down one distinct layer of a YouTube channel. Phases can be run **standalone** in a fresh chat or **chained** by passing a `<= 250-word` **Phase Handoff Notes** block from earlier phases so downstream phases reuse verified numbers instead of re-fetching everything.

```mermaid
flowchart LR
    P1["Phase 1<br/>Strategy & Positioning"] --> P2["Phase 2<br/>Idea Engine"]
    P2 --> P3["Phase 3<br/>Packaging<br/>(Titles + Thumbnails)"]
    P3 --> P4["Phase 4<br/>Hook (0–60s)"]
    P4 --> P5["Phase 5<br/>Story & Retention<br/>Engineering"]
    P5 --> P6["Phase 6<br/>Scripting & Voice"]
    P6 --> P7["Phase 7<br/>Production &<br/>Visual Language"]
    P7 --> P8["Phase 8<br/>Psychology"]
    P8 --> P9["Phase 9<br/>Distribution"]
    P9 --> P10["Phase 10<br/>Brand"]
```

```text
[1] Strategy & Positioning ──► [2] Idea Engine ──► [3] Packaging (Titles + Thumbnails)
                                                          │
[6] Scripting & Voice ◄── [5] Story & Retention ◄── [4] Hook (0–60s)
         │
         ▼
[7] Production & Visual Language ──► [8] Psychology ──► [9] Distribution ──► [10] Brand
```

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

Every phase prompt enforces strict research hygiene so breakdowns remain trustworthy and verifiable:

1. **Never invent a number or quote.** Cite the source and date next to every metric (e.g., `VidIQ, 01 Dec 2026`). If data cannot be found, write `Not found` and note what was tried.
2. **Treat creator statements as claims until verified.** Test self-reported processes against observed data whenever possible.
3. **Prefer repeating patterns over one-offs.** State how many videos support each rule (e.g., *"seen in 31 of 50 videos"*).
4. **Normalize view comparisons.** Compare videos inside similar time windows or use outlier scores (`views ÷ channel median`), noting platform view-counting changes where relevant.
5. **Log partial data openly.** Report failed tools or missing fields in a **Data notes** box rather than guessing.

Every finding in a generated report carries one of **4 color-coded evidence tags**:

| Tag | Color | Hex | Meaning |
| --- | --- | --- | --- |
| **`[FACT]`** | 🟢 Green | `#16A34A` | Verified data from a tool, official/public source, or your own direct count on fetched data |
| **`[ESTIMATE]`** | 🔵 Blue | `#2563EB` | Calculated or estimated value — always shows the method and gives a range |
| **`[CLAIM]`** | 🟠 Amber | `#D97706` | Something a person said (creator, staff, interview, article) — cites who, where, and when |
| **`[OUR READ]`** | 🟣 Purple | `#7C3AED` | Analyst interpretation of an observed pattern |

---

## Quickstart: Prompt-Only Use

You don't need to install anything to run the prompts directly in your favorite AI assistant (especially with web/research connectors enabled):

1. Open any template in [`prompts/`](prompts/), starting with [`phase-01-strategy-and-positioning.md`](prompts/phase-01-strategy-and-positioning.md).
2. Replace the three placeholders with your target channel and optional niche:
   - `{{CHANNEL_NAME}}` — e.g., `Veritasium`
   - `{{CHANNEL_LINK}}` — e.g., `https://www.youtube.com/@veritasium`
   - `{{YOUR_NICHE}}` — e.g., `"science explainers for high school students"` (leave blank for generic/example niches)
3. Paste the prompt into your chat and let the assistant fetch data, analyze the layer, and output:
   - A structured A4 print-ready HTML/PDF handbook
   - A `<= 250-word` **Phase Handoff Notes** block (using [`templates/handoff-notes.md`](templates/handoff-notes.md))
   - A completed phase verification checklist
4. Carry the **Phase Handoff Notes** into the next phase so numbers and conclusions stay consistent across all 10 stages.

---

## Quickstart: `yt-cloner` CLI

The `yt-cloner` CLI runs on **Python >= 3.10** with **zero required runtime dependencies** (stdlib core). Optional extras enable live YouTube metadata fetching (`yt-dlp`), PDF export (`weasyprint`), and development tests (`pytest`).

### Installation

```bash
git clone https://github.com/<owner>/yt-channel-cloner.git
cd yt-channel-cloner

# Core CLI (stdlib only)
pip install -e .

# Optional extras
pip install -e ".[fetch]"    # adds yt-dlp for public YouTube metadata & thumbnail URLs
pip install -e ".[pdf]"      # adds weasyprint for HTML -> PDF handbook export
pip install -e ".[dev]"      # adds pytest for running the test suite
```

### Typical Workflow

```bash
# 1. Inspect available phases and dependencies
yt-cloner list-phases

# 2. Validate prompt templates, frontmatter, and placeholders
yt-cloner validate

# 3. Create a structured workspace for a target channel
yt-cloner init-workspace \
  --channel "Veritasium" \
  --url "https://www.youtube.com/@veritasium" \
  --niche "science explainers" \
  --out workspace/veritasium

# 4. (Optional, requires .[fetch]) Pull public channel metadata, videos & thumbnail URLs
yt-cloner fetch \
  --url "https://www.youtube.com/@veritasium" \
  --out workspace/veritasium/data

# 5. Render a single phase prompt with placeholders filled in
yt-cloner render-prompt 1 \
  --channel "Veritasium" \
  --url "https://www.youtube.com/@veritasium" \
  --niche "science explainers" \
  --out workspace/veritasium/prompts/phase-01.md

# 6. Or render all 10 phase prompts at once
yt-cloner render-all \
  --channel "Veritasium" \
  --url "https://www.youtube.com/@veritasium" \
  --niche "science explainers" \
  --out workspace/veritasium/prompts

# 7. Render a styled A4 handbook HTML (and optionally PDF with .[pdf])
yt-cloner render-handbook \
  --channel "Veritasium" \
  --phase "Phase 1 : Strategy and Positioning" \
  --out workspace/veritasium/handbook.html
```

> Run `yt-cloner <subcommand> --help` for the exact flags supported by each command.

---

## CLI Command Reference

| Command | Purpose |
| --- | --- |
| `yt-cloner list-phases` | Lists all 10 phases discovered from `prompts/phase-*.md` with their phase numbers, slugs, titles, and dependencies. |
| `yt-cloner render-prompt` | Renders a single phase prompt template with `{{CHANNEL_NAME}}`, `{{CHANNEL_LINK}}`, `{{YOUR_NICHE}}`, and optional handoff notes injected. |
| `yt-cloner render-all` | Renders all 10 phase prompt templates into a target directory with placeholders populated. |
| `yt-cloner init-workspace` | Scaffolds a channel research workspace directory containing prompts, handoff notes, and output folders. |
| `yt-cloner fetch` | Fetches public YouTube channel metadata, video list, and `maxresdefault.jpg` thumbnail URLs via `yt-dlp` (optional `.[fetch]` extra). |
| `yt-cloner render-handbook` | Renders [`templates/handbook.html`](templates/handbook.html) with channel metadata, sections, and color-coded evidence tags (optional PDF export via `.[pdf]` extra). |
| `yt-cloner validate` | Checks all prompt templates for valid YAML frontmatter, expected placeholders, checklists, and repository consistency. |

---

## Repository Structure

```text
yt-channel-cloner/
├── .github/
│   └── workflows/
│       └── ci.yml                               # Python 3.12 CI: pytest, validate, list-phases
├── prompts/
│   ├── README.md                                # Phase index, dependency DAG & handoff guide
│   ├── phase-01-strategy-and-positioning.md
│   ├── phase-02-idea-engine.md
│   ├── phase-03-packaging-titles-thumbnails.md
│   ├── phase-04-hook-0-60s.md
│   ├── phase-05-story-and-retention-engineering.md
│   ├── phase-06-scripting-and-voice.md
│   ├── phase-07-production-and-visual-language.md
│   ├── phase-08-psychology.md
│   ├── phase-09-distribution.md
│   └── phase-10-brand.md
├── src/
│   └── yt_cloner/
│       ├── __init__.py
│       ├── cli.py                               # argparse CLI entrypoint (`yt-cloner`)
│       ├── fetcher.py                           # Optional yt-dlp public metadata fetcher
│       ├── prompts.py                           # Prompt discovery, frontmatter parser & renderer
│       └── report.py                            # A4 HTML/PDF handbook renderer
├── templates/
│   ├── handbook.html                            # Print-to-PDF A4 portrait HTML template
│   ├── handoff-notes.md                         # Standardized <= 250-word Phase Handoff Notes
│   └── scoring-rubric.json                      # Structured idea, packaging & hook rubric
├── tests/
│   └── test_cloner.py                           # Unit tests for prompts, CLI & handbook rendering
├── .gitignore
├── LICENSE                                      # MIT License (2026)
├── pyproject.toml                               # Package config & optional extras
└── README.md
```

---

## Handbook Design System

The companion HTML template ([`templates/handbook.html`](templates/handbook.html)) follows a consistent magazine-style A4 layout:

- **Format:** A4 portrait, white background, dark navy text, `#FF3D3D` primary accent
- **Evidence badges:** `[FACT]` (green), `[ESTIMATE]` (blue), `[CLAIM]` (amber), `[OUR READ]` (purple)
- **Visual blocks:** *"In simple words"* beginner callout boxes, KPI stat cards, colored table headers, and `@page` print numbering
- **Export:** Render directly with WeasyPrint (`pip install -e ".[pdf]"`) or open the HTML in any browser and use **Ctrl+P / Cmd+P → Save as PDF → A4 → Background graphics ON**

---

## Roadmap

- [ ] Interactive channel comparison mode (side-by-side outlier and packaging diffs across 3+ competitors)
- [ ] Optional CSV/JSON export for video samples and outlier score calculations
- [ ] Pre-built inline SVG chart generators for pillar donuts, outlier scatter plots, and retention curves
- [ ] Automated handoff-notes word-count enforcement and cross-phase consistency checker
- [ ] Community-contributed niche adaptation packs (explainers, gaming, finance, education, storytelling)

---

## Development & Testing

```bash
pip install -e ".[dev]"
pytest
yt-cloner validate
yt-cloner list-phases
```

Every push and pull request runs this exact suite automatically via [`.github/workflows/ci.yml`](.github/workflows/ci.yml) on Python 3.12.

---

## License

Released under the [MIT License](LICENSE).
