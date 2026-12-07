---
name: tharun-captions
description: Phase 3 of the Tharun Speaks pipeline. Use to transcribe voice with word-level timestamps, chunk into 3-word kinetic caption cards, generate the SRT and the ChatCut subtitle style payload (Inter 800, letterSpacing -4.2, ease-out enter / ease-in exit), and push captions to ChatCut. Also use when captions lag, overflow, or need restyling.
---

# Word-Timed Captions (Phase 3)

Config keys: `captions.*` (chunking, font, stroke, shadow, animation, `sync_offset_ms`, coverage), `canvas.fps`.

## Steps
1. **Transcribe** with Whisper / the MediaUnderstanding service to get **word-level** timestamps. Save `03_words.json`:
   `[{"word": "Still", "start_s": 0.12, "end_s": 0.40}, ...]` — monotonic, seconds.
2. **Chunk + style** (deterministic, from config):
   `python .agents/skills/tharun-captions/scripts/chunk_captions.py --words video-projects/<slug>/03_words.json --out video-projects/<slug>/`
   → `captions.json` (cards with IDs `TXT1-Wnnn`, frames), `captions.srt`, `subtitle_payload.json`. A trailing 1–2 word remainder stays its own final card.
3. **Push to ChatCut** (see `tharun-assembly` for the safe protocol): `edit_captions` with `action: "import_subtitles"` for the SRT, then `action: "set_track_style"` with `subtitle_payload.json`. Read the tool schema first; do not guess parameter names.
4. **Track usage:** `TXT1` = every 3-word card. `TXT2` = keyword/hook emphasis. `TXT3` = CTA words in the final beat (may repeat the same words as `TXT1`).

## Rules
- Never hand-edit the payload JSON; change `captions.*` in config and regenerate.
- Cards are monotonic and non-overlapping; each starts on its first word and ends on its last.
- Enter animation eases **out** (decelerates into rest), exit eases **in** — never linear.
- Natural sentence case; never ALL-CAPS walls of text.
- Captions lag the voice → adjust `captions.sync_offset_ms` (try −40) and regenerate; do not nudge cards by hand.

## Gate
- [ ] Caption coverage ≥ `captions.min_coverage_of_speech_pct` of words (verify with `tharun-critique`)
- [ ] Bottom safe margin ≥ `captions.safe_margin_bottom_px` (read back from ChatCut)
- [ ] `[TOOL_ACCESS]` lines logged

`examples/words.example.json` is synthetic sample data for testing the script only.
