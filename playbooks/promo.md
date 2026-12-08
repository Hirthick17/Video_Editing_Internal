# Promo pipeline (survey / campaign / product ad, 9:16 + 16:9, ChatCut)

Settled decisions for short brand promos that drive one action (a survey, a sign-up, a page visit).
First run: `runs/pgvoice-promo-01` (LupFut "Your PG, your voice" survey, Dec 2026). Apply these; don't re-debate them.

## 1. What is reusable vs per-video
| Reusable (don't rebuild) | Per video (write new) |
|---|---|
| `pipeline/promo_build.py`: spec JSON → ChatCut project (canvas, brand style, assets, MG code, all items in one atomic edit, master limiter). `--validate`, `--rebuild` | `runs/<id>/storyboard.py`: scenes, voice placement, captions, SFX → `spec_9x16.json` + `spec_16x9.json` |
| `mg-library/promo/`: `PromoCard` (headline + photo card + chips + chat bubbles), `PhoneFrame` (back/front layers around a real screen recording), `ListingGlitch` (promise → reality tear), `LoopMark` (brand mark: mid-video wipe + end card with CTA/URL/QR) | Script `content/projects/<product>/scripts/<id>.md` |
| `pipeline/gemini_tts.py` (voice), `pipeline/vo_words.py` (word timings + per-line spans, script-aligned) | Screen recording script (e.g. `content/projects/lupfut/demo/record_pgvoice.py`) |
| `pipeline/make_qr.py` (decode-verified QR), `pipeline/make_loop_mark.py` (LupFut mark SVG/PNG) | Stock picks + credits |

## 2. Order (one pass, ~2 h agent time once assets exist)
1. Script in the target viewer's POV (first person: "I", "my"). One idea per line. Read the brief's don'ts twice.
2. Voice: `gemini_tts.py @vo.txt out.wav --voice <v> --style "<persona>"` for 2–3 voices; `vo_words.py out.wav vo.txt`; pick one.
3. Screen recording on a **local** test server only (never submit a fake answer to the live product). CDP screencast at DSF 3 (Chromium `--force-device-scale-factor=3`).
4. Stock: search, download with curl (Python urllib times out on Pexels), contact-sheet every clip, extract stills for MG photo slots.
5. Storyboard → `promo_build.py spec --validate` → build → `preview_timeline` 12–24 frames + `sound` view → fix → export both ratios → `ebur128` check.

## 3. Settled rules
- **POV is the top rule.** Narrator gender = the person shown as "I". Change one, change the other (v2 swapped every male "I" shot when the voice became female).
- **No time/length claims** in voice, captions, MG text or the CTA (Hirthick, 8 Dec 2026: "4 minutes"/"12 questions" make students think it's long). Say *quick, just tap, no typing*. Don't claim "seconds" unless measured.
- **CTA block:** short CTA ("Take the survey") + short URL without `www.` as one tight unit (gap ≤ 6 px), then QR (white rounded box), then one small privacy line. Hold ≥ 4 s; we hold ~10 s.
- **Brand bug:** the white Loop Block mark, top centre, ~36 px on a 1080-wide canvas (~13 px on a phone screen), from 0 s until the end-card reveal; purple version on light scenes. Files: `brand/lupfut/loop-mark/`.
- **Captions:** ChatCut text items, Inter 800, ≤ 4 words, split on the script's punctuation, words from the script (timing from whisper). White + 6 px dark outline; on light scenes dark text, no outline. **No text background boxes** (ChatCut measures them with a fallback font → box narrower than the text plus a stub).
- **Layout 9:16:** captions at y≈1590 (end card 1720); phone screen 560×1212 at (260,330) so captions fit below. **16:9:** vertical stock as a rounded card on the left, captions bottom centre (end card: top centre).
- **Music:** CC0 only. Time the drop to the story's turn (`MUSIC_START = TURN − drop/rate`); `playbackRate` ≤ 1.1 to reach the target BPM.
- **Mix:** voice ≈ −15 LUFS short-term, music −17 dB under voice, SFX −10…−14 dB; master Limiter ceiling −1.5 dB. Target −14 LUFS integrated, true peak ≤ −1.

## 4. ChatCut gotchas (each cost a rebuild)
| Symptom | Cause | Prevention (already in `promo_build.py` unless noted) |
|---|---|---|
| MG push returns no assetId | `reference_review_required` when the project has no Design Style | Spec `designStyleId` (LupFut = `da73bbb9…`) is applied before MG import |
| 16:9 project renders 1080×1920 | `create_project` ignores compositionWidth/Height | `manage_timelines update` sets the canvas |
| "does not support audio level changes" | volume on a picture-only (`media:"video"`) item | Don't set volume on video items |
| 1-frame overlap rejects the whole batch | rounding start and duration separately | durationFrames = f(start+dur) − f(start) |
| Peak 0.0 dBFS after raising voice | no bus limiting | Spec `master` → Limiter on master (added once) |
| Whisper splits a brand word ("Lovefoot") into the wrong line | unmatched word inherited the previous line | `vo_words.py` assigns unmatched words to the nearer neighbour in time |
