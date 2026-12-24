# End-to-End Video Production Pipeline (Stage 3)

Once a Channel DNA Blueprint and `<channel-slug>-video-creator` Skill exist, execute this 6-step workflow to produce a complete, original video matching the reference channel's style.

## Step 1: Verified Topic Research & Outlier Ideation
1. Run live web/trend research in the user's target niche and language (news, science/history/case studies, Reddit/YouTube trending topics, Google Trends, credible primary sources).
2. **Fact-Verification Rule:** Every statistic, date, name, or claim must come from a verified source. Never fabricate facts.
3. Map findings onto the reference channel's **Format Families** and **`[SLOT]` Idea Templates**.
4. Generate **10 candidate video ideas**, each with:
   - Working Title (using a winning title formula)
   - Core Premise & Curiosity Gap
   - Verified Fact Source(s)
   - Score out of 100 using `templates/scoring-rubric.json` (Idea Quality + Packaging Potential + Hook Strength)
5. Ask the user to pick an idea (or auto-select #1 if the user requested full end-to-end execution).

## Step 2: Packaging (Titles + Thumbnail)
- **5 Title Options:** Built strictly from the channel's proven `[SLOT]` formulas, respecting the character count and mobile cut-off window.
- **Thumbnail Blueprint:**
  - Single frozen-moment concept that **complements** (never repeats) the title.
  - Layout wireframe (foreground subject, stakes object, background contrast, rule-of-thirds placement).
  - Exact hex palette from the channel's Visual DNA.
  - Text overlay: `0–4 words` max, high contrast, readable at phone size.
  - **AI Image Prompt:** Copy-paste prompt in the locked visual style (or generate the thumbnail directly if an image generation tool is available).

## Step 3: Hook & Retention Architecture
- **Long-Form (0–60s):** Second-by-second table (`0–5s`, `5–15s`, `15–30s`, `30–60s`) confirming the thumbnail/title promise immediately, introducing the "raise" (extra twist/stake), and planting 2–3 open loops.
- **Shorts / Reels (0–3s):** Visual shock/pattern-interrupt frame + paradox/high-stakes opening line in `< 12 words`.
- **Full Beat-Map:** Map acts/segments, stakes escalation curve, re-engagement twists, and the exact payoff + fast ending rule (no bloated outro).

## Step 4: Full Voiceover Script
Write the complete, word-for-word narration script matching:
- Target **WPM** and **duration**
- Target **sentence length** and **reading level**
- Target **language** (English, Hindi, Hinglish, etc.) and **pronoun POV**
- Inline production cues: `[VISUAL: ...]`, `[SFX: ...]`, `[BGM: ...]`, `[ON-SCREEN TEXT: ...]`
- Natural, channel-authentic CTA placement.

## Step 5: Scene-by-Scene Visual Storyboard & Production/Render Kit
Produce a complete timestamped storyboard table:

| Beat / Time | Spoken Narration | Shot Type & Camera Motion | Visual / AI Image-Video Prompt (with Style Lock) | On-Screen Text / Graphic | SFX & Music Cue |
| --- | --- | --- | --- | --- | --- |

If the AI environment has **image generation, video generation, TTS, and shell/FFmpeg** tools AND the user asks to render the actual MP4 video:
1. Synthesize voiceover audio (matching the channel's voice register/pacing).
2. Generate key visual plates/clips using the locked Visual Style Prompt.
3. Composite video in the exact target aspect ratio (`16:9` at `1920x1080` or `9:16` at `1080x1920`, `30/60 fps`) with kinetic motion, word-synced captions in the analyzed typography, ducked BGM + SFX, and `-14 LUFS` loudness normalization.
4. Visually inspect rendered frames for text clipping, safe-zone compliance, and audio/video sync before delivering.

## Step 6: Publishing & Distribution Package
Deliver ready-to-paste upload metadata:
- Final Title + 2 A/B Test Alternates
- SEO Description (structured like the reference channel)
- Chapters / Timestamps
- Tags & Hashtags
- Pinned Comment (engagement driver)
- End-Screen Video Bridge + Shorts Repurposing Cut-Points
- Recommended Upload Day & Time Window
