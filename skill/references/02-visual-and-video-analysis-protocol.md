# Visual, Video & Audio Forensic Analysis Protocol

To replicate a YouTube channel's video style accurately, **watch and inspect the actual visuals and audio** — never rely solely on titles or metadata.

## 1. Sample Selection
Select **4 to 6 videos** from the target channel:
- **2–3 Top Outliers** (highest outlier score in the last 12–24 months)
- **1–2 Average / Baseline Videos**
- **1–2 Flops** (lowest outlier score in the same period, to spot what hurts retention)
- If the channel publishes Shorts, add **3–5 recent Shorts** analyzed separately.

## 2. Automated Extraction (When Shell Access Is Available)
Run `scripts/analyze_channel.py` to pull:
- Channel video list (views, likes, duration, publish date, outlier score, top outliers vs. flops)
- Full-resolution thumbnails (`maxresdefault.jpg`) for visual inspection
- Transcripts / captions (preferring manual captions over auto-generated)
- Optional frame contact sheets (via `ffmpeg` if installed):
  - **Hook Window (0–60s):** 1 frame every 2 seconds (or every 1s for Shorts)
  - **Body & Ending:** 1 frame every 20–30 seconds + climax/outro frames

If shell access is not available, inspect thumbnails, transcripts, and video frames using available web/YouTube/multimodal tools and note any limitations in **Data Notes**.

## 3. Visual DNA Checklist (Extract Concrete Specs, Not Vague Adjectives)

| Dimension | Exact Measurements to Capture |
| --- | --- |
| **Aspect Ratio & Resolution** | `16:9` (1920x1080 / 4K) or `9:16` (1080x1920 Shorts), FPS (`24`, `30`, or `60`). |
| **Visual Medium** | Live-action camera, 3D CGI/Blender, 2D vector/paper-cutout, motion graphics, AI-illustrated scenes, faceless stock + kinetic overlays, screen-capture, etc. |
| **Shot Composition & Mix** | Estimated % of wide, medium, close-up, extreme close-up, POV, top-down, split-screen, and graphic-only frames. |
| **Camera Motion** | Static, handheld, slow push-in/zoom, 2.5D parallax, whip-pan, punch-in jump cuts (and frequency). |
| **Cut Rate & Pacing** | Cuts per minute in Hook (0–60s) vs. Middle vs. Ending; average shot length (seconds). |
| **Color Palette (Hex Codes)** | Primary background hex, secondary surface hex, main accent hex, highlight/alert hex, overall mood (high-key bright vs. dark cinematic). |
| **Lighting & Grading** | High-contrast vs. soft studio, rim lighting, vignette, warm vs. cool tint, saturation level. |
| **Captions & Typography** | Burned-in captions (yes/no), font style (bold sans, condensed display, serif), word-by-word highlight color, stroke/shadow, screen position (lower-third, center), words per caption block. |
| **On-Screen Graphics & HUD** | Counters, timers, maps, arrows, callout boxes, red circles, progress bars, news/paper cutouts, icons — frequency & style. |
| **Transitions & Effects** | Hard cuts (%), zoom transitions, glitch/flash, speed ramps, freeze-frames, screen shake. |

## 4. Audio, Voice & Music DNA Checklist
- **Narration Speed (WPM):** Measure words per minute in the hook vs. body vs. outro.
- **Voice Persona & Delivery:** Gender/age register, energy level (calm documentary, high-energy urgent, dramatic storytelling, conversational peer), pitch variation, pauses.
- **Music Architecture:** Opening track mood/genre, tempo/BPM (`[ESTIMATE]`), where music switches (e.g., tense/dark during problem → calm/uplifting on solution/fix), where music drops to **complete silence** for impact.
- **SFX Signature:** Whooshes, risers, bass hits, camera shutters, pop/click sounds, keyboard/paper textures — approximate SFX count per minute and sync to visual cuts.
- **Mix Target:** Voice-over prominence over ducked BGM (standard YouTube loudness target `-14 LUFS`, dialogue clear above music bed).

## 5. Visual Replication Style Prompt (Output Requirement)
Translate the findings above into a **reusable Visual Style Lock Prompt** (50–120 words) that can be prepended to every scene's image/video generation prompt or motion-graphics script so every generated frame looks unmistakably like the analyzed channel's aesthetic — without copying copyrighted characters, logos, or faces.
