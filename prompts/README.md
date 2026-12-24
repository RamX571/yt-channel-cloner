# Prompt Templates — 10-Phase YouTube Channel Breakdown System

This directory contains the complete, standalone, parameterized prompt templates for all **10 phases** of the YouTube channel reverse-engineering system.

Each prompt is designed to produce a day-one intern handbook PDF (`Phase N : <Title>`), a companion spreadsheet (`.xlsx`) with working formulas when calculations apply, a `PHASE N HANDOFF NOTES` block (max 250 words), and a completed verification checklist.

---

## Index of All 10 Phases

| Phase | Title | File | Depends On | Focus ("In simple words") |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Strategy and Positioning | [phase-01-strategy-and-positioning.md](phase-01-strategy-and-positioning.md) | — | Market, audience, promise, content pillars, competitors, differentiation, and monetization |
| 2 | Idea Engine | [phase-02-idea-engine.md](phase-02-idea-engine.md) | 1 | Idea sourcing, winning vs. losing ideas, repeating formats, and hit formulas |
| 3 | Packaging (Titles and Thumbnails) | [phase-03-packaging-titles-thumbnails.md](phase-03-packaging-titles-thumbnails.md) | 1, 2 | Title formulas, thumbnail composition/color/faces, and how title + thumbnail pair |
| 4 | Hook (0-60 s) | [phase-04-hook-0-60s.md](phase-04-hook-0-60s.md) | 2, 3 | Second-by-second first 60s, confirming the packaging promise, keeping viewers past minute 1 |
| 5 | Story and Retention Engineering | [phase-05-story-and-retention-engineering.md](phase-05-story-and-retention-engineering.md) | 2, 4 | Story backbone, escalation, surprise pacing, rising stakes, and ending design |
| 6 | Scripting and Voice | [phase-06-scripting-and-voice.md](phase-06-scripting-and-voice.md) | 4, 5 | Speaking pace (WPM), reading level, vocabulary fingerprint, catchphrases, tone, and localisation |
| 7 | Production and Visual Language | [phase-07-production-and-visual-language.md](phase-07-production-and-visual-language.md) | 4, 5, 6 | Shot types, cuts/min, camera/lens, lighting/grade, graphics, captions, music, SFX, and mix |
| 8 | Psychology | [phase-08-psychology.md](phase-08-psychology.md) | 1, 3, 4, 5 | Emotional triggers, trigger stacks, cognitive biases, viewer arcs, trust, and ethics |
| 9 | Distribution | [phase-09-distribution.md](phase-09-distribution.md) | 1, 2, 3 | Upload schedule, cadence, length strategy, Shorts vs. long-form, dubbing, network, cross-platform |
| 10 | Brand | [phase-10-brand.md](phase-10-brand.md) | 1, 6, 8, 9 | Host persona, recurring cast, rituals, brand identity, engagement, communities, and equity |

---

## Dependency DAG & Handoff Chaining

Every prompt **works completely standalone** in a fresh chat. However, pasting the `PHASE N HANDOFF NOTES` block (max 250 words) or attaching the PDFs from earlier phases prevents duplicate data fetching and keeps numbers consistent across all 10 handbooks.

```mermaid
flowchart TD
    P1["Phase 1: Strategy & Positioning"]
    P2["Phase 2: Idea Engine"]
    P3["Phase 3: Packaging"]
    P4["Phase 4: Hook (0-60 s)"]
    P5["Phase 5: Story & Retention"]
    P6["Phase 6: Scripting & Voice"]
    P7["Phase 7: Production & Visual Language"]
    P8["Phase 8: Psychology"]
    P9["Phase 9: Distribution"]
    P10["Phase 10: Brand"]

    P1 --> P2
    P1 --> P3
    P2 --> P3
    P2 --> P4
    P3 --> P4
    P2 --> P5
    P4 --> P5
    P4 --> P6
    P5 --> P6
    P4 --> P7
    P5 --> P7
    P6 --> P7
    P1 --> P8
    P3 --> P8
    P4 --> P8
    P5 --> P8
    P1 --> P9
    P2 --> P9
    P3 --> P9
    P1 --> P10
    P6 --> P10
    P8 --> P10
    P9 --> P10
```

### Recommended Execution Order & Handoff Mapping

1. **Phase 1** → Foundation (niche, audience, geography, positioning, content pillars).
2. **Phase 2** ← Paste **Phase 1** handoff notes (niche, audience, content pillars).
3. **Phase 3** ← Paste **Phase 1** + **Phase 2** handoff notes (formats, idea DNA).
4. **Phase 4** ← Paste **Phase 2** + **Phase 3** handoff notes (formats, packaging promise).
5. **Phase 5** ← Paste **Phase 2** + **Phase 4** handoff notes (formats, hook).
6. **Phase 6** ← Paste **Phase 4** + **Phase 5** handoff notes (hook, story structure).
7. **Phase 7** ← Paste **Phase 4** + **Phase 5** + **Phase 6** handoff notes (hook, story, voice).
8. **Phase 8** ← Paste **Phase 1** + **Phase 3** + **Phase 4** + **Phase 5** handoff notes (audience, packaging, hook, story).
9. **Phase 9** ← Paste **Phase 1** + **Phase 2** + **Phase 3** handoff notes (audience/geography, idea timing, packaging).
10. **Phase 10** ← Paste **Phase 1** + **Phase 6** + **Phase 8** + **Phase 9** handoff notes (audience/positioning, voice, psychology, distribution).

> **Tip:** Phases **7**, **8**, and **9** have no dependency on each other once their upstream phases are done, so you can run them in parallel.

---

## Placeholders & How to Use

Every prompt file uses three standardized template placeholders:

| Placeholder | Required | Description | Example |
| :--- | :---: | :--- | :--- |
| `{{CHANNEL_NAME}}` | Yes | Display name of the target YouTube channel | `Veritasium` |
| `{{CHANNEL_LINK}}` | Yes | Full URL to the target YouTube channel | `https://www.youtube.com/@veritasium` |
| `{{YOUR_NICHE}}` | Optional | Your own channel/niche for adapted worked examples (leave blank for generic examples) | `"science explainers for Indian students"` |

### Option 1: Manual copy-paste
Open the desired `phase-XX-*.md` file, replace `{{CHANNEL_NAME}}`, `{{CHANNEL_LINK}}`, and optionally `{{YOUR_NICHE}}`, then paste the body (everything below the YAML `---` frontmatter) into your AI research session.

### Option 2: Render via `yt-cloner` CLI
```bash
# Render a single phase (with optional handoff notes injected)
yt-cloner render-prompt 6 \
  --channel "Veritasium" \
  --url "https://www.youtube.com/@veritasium" \
  --niche "science explainers"

# Render all 10 phases into an output folder
yt-cloner render-all \
  --channel "Veritasium" \
  --url "https://www.youtube.com/@veritasium" \
  --niche "science explainers" \
  --out ./rendered-prompts
```

---

## Evidence Tags (Shared Across All 10 Phases)

Every finding in every phase handbook must be labeled with one of four color-coded tags:

- `[FACT]` — Verified data from a tool, official/public source, or direct count (**green**)
- `[ESTIMATE]` — Calculated or estimated value; must show method and range (**blue**)
- `[CLAIM]` — Statement by a person (creator, staff, interview, article) with who, where, and when (**amber**)
- `[OUR READ]` — Interpretation of a recurring pattern (**purple**)

## YAML Frontmatter Schema

Every `phase-XX-*.md` file starts with YAML frontmatter containing:

- `phase` — Integer phase number (`1`–`10`)
- `title` — Human-readable phase title
- `slug` — URL/filename-friendly slug
- `depends_on` — List of upstream phase numbers whose handoff notes are most useful
- `outputs` — List of expected deliverables produced by the prompt
