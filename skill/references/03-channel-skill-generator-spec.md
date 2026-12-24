# Channel-Clone Video-Creator Skill Generator Spec

After completing Stage 1 (Channel & Visual Forensic Analysis), your primary deliverable is a **standalone, reusable AI Skill** modeled after the analyzed YouTube channel so the user can upload it to **Gemini**, **Claude**, or **ChatGPT** and generate unlimited original videos in that channel's exact style.

## Output Package Layout

Generate a folder named `<channel-slug>-video-creator/` (lowercase letters, digits, hyphens only, e.g., `veritasium-style-video-creator`):

```text
<channel-slug>-video-creator/
├── SKILL.md                                   # Complete self-contained skill entrypoint (YAML frontmatter + 6-stage video pipeline)
└── references/
    ├── channel-dna-blueprint.md               # Verified 10-layer analysis summary ([FACT]/[ESTIMATE]/[CLAIM]/[OUR READ])
    ├── topic-research-and-rubric.md           # Format families, [SLOT] idea templates, live web/trend research SOP, 100-pt rubric
    ├── packaging-and-script-guide.md          # Title formulas, thumbnail wireframes, 0-60s hook timeline, voice/WPM/transition rules
    └── visual-audio-production-spec.md        # Exact visual style lock, hex palette, caption rules, cut rate, BGM/SFX & render guide
```

## Universal Compatibility Rules (Gemini + Claude + ChatGPT)

1. **Valid YAML Frontmatter in `SKILL.md`:**
   ```yaml
   ---
   name: <channel-slug>-video-creator
   description: >-
     End-to-end <aspect-ratio> <language> video creator modeled on <Reference Channel>'s
     verified style: live topic research & outlier scoring, packaging (titles + thumbnail),
     <hook-window> hook engineering, full voiceover script, scene-by-scene visual storyboard
     & AI/FFmpeg production specs, and YouTube publishing kit.
   ---
   ```
2. **Self-Contained `SKILL.md`:** Even if a user uploads ONLY `SKILL.md` (without the `.zip`), `SKILL.md` MUST contain enough concrete rules (niche, format formulas, title formulas, hook blueprint, WPM/tone rules, hex palette, visual style lock prompt, caption spec, audio/BGM rules, and 6-step workflow) to produce a full video end-to-end.
3. **Rich `references/` Folder:** Holds the deeper data tables, outlier examples, 20-idea seed bank, full scoring rubric, and visual/audio specs for platforms that support multi-file ZIP skills.
4. **ZIP Packaging:** When shell execution is available, run:
   ```bash
   python3 scripts/package_generated_skill.py <path-to-channel-slug-video-creator>
   ```
   This validates YAML frontmatter and builds `<channel-slug>-video-creator-skill.zip` with `SKILL.md` at the ZIP root so it uploads cleanly to Gemini, Claude, and ChatGPT.

## Mandatory Sections Inside Every Generated `SKILL.md`

Use `templates/generated-channel-skill-template.md` as the skeleton and populate every bracketed slot with **verified data from Stage 1** (never leave `[TBD]` or generic placeholders):

1. **Channel Style DNA Snapshot** (Niche, ICP, 1-sentence promise, format/aspect ratio, median/outlier benchmarks).
2. **Stage 1 — Topic Research & Outlier Idea Engine** (Live research rules, zero-fake-facts guardrail, the channel's exact Format Families + `[SLOT]` templates, 100-point scoring rubric, output 10 fresh ideas).
3. **Stage 2 — Packaging Blueprint (Titles + Thumbnail)** (Top 5 title formulas with `[SLOTS]`, thumbnail layout wireframe, hex palette, mobile legibility rules, ready-to-run AI Thumbnail Prompt).
4. **Stage 3 — Hook & Retention Beat-Map** (0–60s long-form or 0–3s Shorts second-by-second formula, promise confirmation timing, open loops, escalation curve, anti-patterns to avoid).
5. **Stage 4 — Full Script & Voice Direction** (Exact WPM, sentence length, reading level, POV, catchphrases/transitions, CTA placement, TTS/voiceover direction).
6. **Stage 5 — Visual Storyboard, Asset Prompts & Video Render Spec** (Locked Visual Style Prompt, shot mix, cuts/min, hex color system, burned-in caption typography, SFX/BGM shift cues, scene-by-scene production table, and optional Python/FFmpeg/AI-video render instructions).
7. **Stage 6 — Publishing & Distribution Package** (SEO description template, chapters, tags, pinned comment, upload cadence/window, Shorts cutdown plan).
8. **Originality & Ethics Guardrails** (Steal / Adapt / Avoid table: replicate craft, never plagiarize scripts, likenesses, logos, or copyrighted media).
