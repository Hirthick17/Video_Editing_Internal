# Reference study: Tharun Speaks Shorts (measured 2026-12-01)

Private study for calibrating the style config. The source videos stay on `D:\HirthicksVision\references\tharun\` and are never published or reused. Measured with ffmpeg scene detection (threshold 0.28) plus contact sheets (1 frame / 2 s; hooks at 4 frames / s).

## Measured numbers

| Video | Views | Length | Cuts / 10 s | Median shot | Longest shot | Cuts in first 5 s |
|---|---|---|---|---|---|---|
| XRfIekZdHD0 "Secret Productivity HACK" | 504k | 51 s | 6.1 | 1.25 s | 10.7 s | 6 |
| FQC4UEmOIGU "feeling LOST" | 423k | 70 s | 8.9 | 0.96 s | 4.4 s | 1 |
| quZxnSxWnEM "10 AI tools" | 321k | 72 s | 5.1 | 1.60 s | 6.4 s | 0 |
| 1ArOI3CR48A "10000 Episodes of Anime" | 176k | 60 s | 6.5 | 1.42 s | 5.8 s | 5 |

Bursts of cuts 0.04–0.08 s apart are flash or glitch transitions, not separate shots. The longest holds are always covered by moving graphics or text.

**What this changes in the current config:**
- `duration.target_s` 35 → **~60** (range 50–75).
- `cadence.target_cut_interval_s` 2.0 → **~1.3** (median 0.96–1.6).
- Hook: the first 3–5 s carry a glitch/flash burst or a big-number graphic.

## Visual grammar (from contact sheets)

1. **Captions show one word at a time, built into a stack where words vary in size.** Words appear as spoken and pile into a small layout: the keyword is huge and bold, and connecting words are small ("I can / **double** / your / productivity"; "If you give me / **60** / seconds"). This is not 3-word cards. Font: geometric grotesk, bold, tight tracking. White, no stroke, soft shadow. Position: chest height (~55–70% down the frame), centred.
2. **Text behind the subject.** Giant numbers or keywords sit behind the head (person cutout), often glowing or flickering on and off for 2–3 frames.
3. **The talking head is the spine.** A fixed spot with warm practical lights, a visible lav mic, and jump-cut punch-ins between takes. A second camera angle or location is used occasionally.
4. **B-roll every 2–4 s:** illustrations (Indian cartoon style), desaturated grainy B&W stock, real photos (graduation), screenshots on white or dark cards.
5. **Full-screen typography cards:** a white background with black stacked text, or a dark gradient with small explainer text.
6. **Simple explainer diagrams** (slider + emoji, "sweet spot") on a dark gradient.
7. **Product/tool segments (the "10 AI tools" video):** the camera frame shrinks into a band with black above and below, captions sit in the black band, and 3D app icons and a phone mockup tumble on a dark background. Screenshots appear as cards. This is the template for LupFut product episodes.
8. **CTA:** a QR-code card ("Scan this QR code") plus a spoken "DMs".

## Not yet measured
- Loudness and SFX density (the ffmpeg ebur128 parse failed; redo with the per-window M values).
- Exact caption timing against speech (needs ChatCut transcription of the references in the private study project).

## Storytelling reference: 6e1k7s2Uy6Y "Kutty Story" (a different creator, not Tharun) — 1.47M views, 169 s
- Pace is calmer than Tharun: 3.7 cuts / 10 s, median shot 2.3 s, longest 8.4 s, 1 cut in the first 5 s.
- Hook: split screen (movie still on top, face below) + a curiosity question ("Do you know a 16-year-old clerk became the world's first billionaire?").
- Captions: small, light, sentence-length subtitles; an occasional bold keyword ("**kutty story**"). Story clarity over kinetic energy.
- B-roll: archival photos and footage in a 16:9 band on black, used as story evidence every 1–3 lines.
- Lesson for Hirthick: story Shorts can run long (169 s) when every line advances the story and the visuals act as proof. Use this structure (question hook → story beats with evidence → turn → lesson) and Tharun's energy only for the hook and emphasis.
