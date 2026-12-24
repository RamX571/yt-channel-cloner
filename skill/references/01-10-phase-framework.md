# 10-Phase YouTube Channel Breakdown Framework

This reference summarizes the 10-layer reverse-engineering pipeline. For full deep-dive prompts and checklists, open the corresponding file in `references/phases/`.

## Phase Map & Dependencies

| Phase | Layer | Core Outputs for Channel DNA | Depends On | Prompt File |
| :---: | --- | --- | :---: | --- |
| 1 | **Strategy & Positioning** | Niche funnel, ICP personas, 1-sentence promise, 4–5 content pillars, TAM, competitor moat, business model, risks | — | `references/phases/phase-01-strategy-and-positioning.md` |
| 2 | **Idea Engine** | Median views, outlier scores, top 10 outliers vs. flops, format families & lifecycles, `[SLOT]` templates + twists, Idea DNA formula, scoring rubric | 1 | `references/phases/phase-02-idea-engine.md` |
| 3 | **Packaging (Titles + Thumbnails)** | Title character/word counts, `[SLOT]` title formulas, curiosity mechanics, thumbnail composition/faces/hex colors/text/props, mobile legibility, title-thumbnail teamwork | 1, 2 | `references/phases/phase-03-packaging-titles-thumbnails.md` |
| 4 | **Hook (0–60s / 0–3s Shorts)** | First frame vs. thumbnail match, first spoken sentence, second-by-second 0–60s table, promise confirmation timing, the "raise", open loops, hook WPM & cut rate, anti-patterns | 2, 3 | `references/phases/phase-04-hook-0-60s.md` |
| 5 | **Story & Retention Engineering** | Story spine, minute-by-minute beat map, act lengths, re-engagement intervals, stakes escalation curve, open-loop ledger, tension/relief rhythm, sponsor blend, payoff & ending | 2, 4 | `references/phases/phase-05-story-and-retention-engineering.md` |
| 6 | **Scripting & Voice** | WPM (hook vs. body vs. ending), sentence length, reading grade, vocabulary fingerprint, catchphrases, pronoun POV, narration techniques, transitions, CTA & localization rules | 4, 5 | `references/phases/phase-06-scripting-and-voice.md` |
| 7 | **Production & Visual Language** | Shot mix, cuts per minute, camera/lens/art style, lighting & hex grade, sets/locations, on-screen graphics, caption typography, music BPM/mood, SFX & silence, B-roll, transitions | 4, 5, 6 | `references/phases/phase-07-production-and-visual-language.md` |
| 8 | **Psychology** | Psychological trigger stack (outliers vs. flops), cognitive biases (Zeigarnik, anchoring, peak-end, loss aversion), emotional arc, comment sentiment, clickbait-regret prevention | 1, 3, 4, 5 | `references/phases/phase-08-psychology.md` |
| 9 | **Distribution** | Upload weekday/time, cadence gaps, length strategy, long-form vs. Shorts vs. live, view-growth curve, post-publish packaging tests, metadata/chapters, dubbing, cross-platform clips | 1, 2, 3 | `references/phases/phase-09-distribution.md` |
| 10 | **Brand** | Host/narrator archetype, recurring cast, signature rituals, visual brand kit, values/mission, engagement rates vs. competitors, fan communities, trust contract | 1, 6, 8, 9 | `references/phases/phase-10-brand.md` |

## Honesty Rules & Evidence Tags

Every factual claim, count, or interpretation MUST carry one of these 4 tags:
- **`[FACT]`** (`#16A34A` Green): Verified data from a tool, official/public source, or direct count on fetched videos/frames. Always include source and date.
- **`[ESTIMATE]`** (`#2563EB` Blue): Calculated or estimated value. Always show the exact method and give a range.
- **`[CLAIM]`** (`#D97706` Amber): Statement made by the creator, staff, interview, or article. Cite who, where, and when — treat as unverified until tested against observed data.
- **`[OUR READ]`** (`#7C3AED` Purple): Analyst interpretation of a repeating pattern.

## Normalization Rules
- **Outlier Score:** `video_views / median_views_of_comparable_window`. Always compare videos from similar age windows so newer uploads are not unfairly penalized.
- **Sample Size:** Cite how many videos support each rule (e.g., *"seen in 16 of 20 long-form uploads"*).
- **Missing Data:** Never fabricate numbers. Write `Not found` and record what failed in a **Data Notes** block.
