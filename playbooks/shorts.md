# Hirthick's Vision: Editing Playbook (agent reads this first, every video)

Purpose: decisions already settled are applied instantly, not re-debated. Each rule cites
the run that proved it. When a run shows a rule is wrong, change it here and note the run.
Run logs live in `runs/<video-slug>/RUN_LOG.md`. Entry point for agents: `AGENTS.md`.

## 0. Environment (settled)
| Decision | Value | Why / proof |
|---|---|---|
| Editor | ChatCut Desktop only; the edit must be visible on its timeline | Hirthick, 2026-12-01 |
| Tool route | Native MCP tools; if the session says "not connected", use the CLI at once: `npx --yes @chatcut/cli@latest tools call <tool> --args-file <json> --json` (helper: `pipeline/cc.sh`) | test-01: native link dropped after a Desktop update, CLI worked in ~3 s per call |
| JSON args | Always write args to a file (paths contain an apostrophe: `Hirthick's_vision`) | test-01: shell quoting broke twice |
| Storage | Scripts on C:; venv, models, footage, downloads on D: (`D:\HirthicksVision\`) | D-025 |
| Media import | `push_asset` links media in place (no copy). A-roll with transcription, B-roll `skipTranscription:true`, old finals `mediaPoolVisibility:"hidden"` | test-01: project on C: was 9 MB with 1.1 GB of footage |
| Cost rule | Free features only: cuts, captions, library MG + SFX, Pexels/Pixabay. No `submit_*` generation, no cloud export | D-027; docs: transcription and local export cost 0 credits |
| Dictation | "CapCut", "ChatGPT", "chat cat" in Hirthick's messages mean ChatCut | 2026-12-01 |

## 1. Transcription (settled)
| Decision | Value | Why |
|---|---|---|
| ASR for Tamil/Tanglish | Local Whisper large-v3 on the RTX 2050: `pipeline/transcribe_local.py` (VAD on, `condition_on_previous_text=False`) | ChatCut Tamil ASR looped and formalised speech in test-01 |
| ChatCut ASR | Still runs on import (free); used only for Script cut timing, never for caption text | |
| Captions | Tanglish = exact spoken words in Latin letters; English words stay English; never translate | D-027 |
| Whisper alone? | No. On phone-mic Tanglish it hallucinated on 4/11 takes. Use Whisper for word **timings**, and a text pass for **words**: Gemini 2.5 Flash (free API, audio + Whisper JSON → Tanglish per timed segment, timings locked) when `GEMINI_API_KEY` is set; otherwise the creator's script | test-01 |
| Speed | 4 GB RTX 2050 runs ~1.35× real time at beam 5. Try `beam_size=1` next run and log quality | test-01 |
| Re-edit of an old video | Read the old final's burned-in captions (2 fps contact sheets) + `align_final_to_raw.py` → exact words and source ranges in ~10 min | test-01 |

## 5. B-roll
| Decision | Default | Source |
|---|---|---|
| Stock | Pixabay via `search_stock_media` (Pexels returned nothing); download to `D:\HirthicksVision\stock\<slug>\` and link | test-01 |
| Never | Other creators' clips (copyright strike risk) | Hirthick's old edit used them |

## 2. Story and cut (defaults; tune per video)
| Decision | Default | Source |
|---|---|---|
| Length | 50–65 s | Tharun refs 51–72 s |
| Structure | Question/number hook (≤3 s) → pain/story beats → numbered mistakes or steps → lesson → CTA | Tharun + "Kutty Story" ref |
| Retakes | Keep the last complete take of each line; never splice mid-sentence across takes | ChatCut talking-head skill |
| Pauses | `pipeline/energy_cut.py` (audio energy, -38 dB, 0.4 s, pad 0.12 s). **Never `clean_script` on Tamil footage** | test-01: clean_script removed 55.5 s of real speech because ChatCut ASR labelled it silence |
| Verify every automatic cut | Measure loudness of every removed range; > -30 dB = speech was cut → revert | test-01 row 8 |
| Max hold without an interrupt | 3 s (cut, punch-in, B-roll, word card or SFX) | Tharun longest holds are always covered; Hirthick's old edit had 9–10.5 s dead gaps |
| Punch-in | Alternate 100% / 115% scale on consecutive A-roll clips from the same take | jump-cut cover, free |

## 3. Captions (defaults)
| Decision | Default |
|---|---|
| Unit | 1–3 words per card, cut on speech |
| Font | Bold geometric sans, white, soft shadow; keyword cards larger and yellow |
| Position | Chest height (~62% down), centred |

| Caption style (approved by Hirthick, test-01 rev 2) | No template. Track style: **Inter 800, 96 px, letter spacing -0.04em**, line height 1.0, white, `shadowStrength` 75, no stroke, `activeToken` #FFE600, `reveal` progressive by word; track layout left 40, top 1360, 1000×240. Kinetic Poster template rejected: serif, collided with titles, dropped words |
| Caption vs keyword title | While a keyword graphic is on screen, hide the overlapping caption cards (the title *is* the caption) |
| Keyword graphic | **Use my template `f5f3ec09-5983-41fe-805c-ee11d67260c4` "Hirthick Impact Word (Inter ExtraBold)"** (patched copy of library `68056db0…`). Item left -420, top 420, 1920×1080. Props: `fontFamily` Inter, `fontWeight` 800, `widthScale` 1.6 (words) / 1.25 (counters), `maxWidth` 920, `letterSpacing` -0.045em, `align` center, `anchorX` 960, `anchorY` 960–980, `labelWeight` 700, `labelLetterSpacing` 0.12em, `labelShadow` true. Yellow #FFE600; red #FF3B30 for failure words. **Never Anton** (Hirthick, 2026-12-01) |
| Graphics density | One keyword graphic every ~5–8 s across the **whole** video, not only the first half. Pick the words that carry the story: numbers, mistake names, the failure word, the call to action |

## 4. Sound (defaults)
| Event | Library SFX id (free) |
|---|---|
| Hook / number reveal | `definitive-punch-impact`, `explosive-flash-impact` |
| Title / mistake | `deep-arrival-boom` |
| B-roll in | `airy-short-whoosh`, `micro-whip-pan`, `breezy-whip-whoosh` |
| Failure moment | `record-scratch-stop` |
| End | `correct-answer-ding` |
| Placement | Natural length (lengths vary 0.6–3.5 s, so never fix `durationFrames`), round-robin over 4 tracks |
| Music energy | **High-energy by default** (Hirthick, 2026-12-01): driving beat, 110–140 BPM, punchy drums (hip-hop / trap / EDM / phonk / upbeat electronic). Search terms: "energetic", "hype", "upbeat trap", "workout", "epic beat". Lo-fi only if Hirthick asks for a calm video. Measure: the chosen section should hold short-term loudness within ~3 dB from the hook to the end (no long breakdowns) |
| Music | Background music every video. Source: `search_stock_media kind:music`; **CC0 only** (CC-BY-NC = non-commercial, unsafe for a monetised channel; CC-BY needs a credit line in the description). Proven: Freesound 691510 "Vanilla Lofi Beat" (3:04) from 20 s. Pick the start so the build sits under the hook and the beat drops when the story starts. Store in `D:\HirthicksVision\music\` with the licence in the filename. Level -12 dB (about 13 dB under voice), fade in 15 / out 45 frames |
| Levels | Hits -16/-18 dB, whooshes -12 dB. Voice track: `builtin:audio-effect-dialogue-level` (threshold -30, ratio 3, makeup 6). Master: `builtin:audio-effect-limiter` (ceiling -1, input gain tuned until `preview_timeline sound` reads -14 ±0.5 LUFS) |

## 2b. Cut quality gate (run after every A-roll change)
1. For each piece, measure RMS 80 ms inside and 150 ms outside both edges.
2. Edge > -35 dB = cut lands on sound. Move it to the nearest quiet run (< -42 dB, ≥ 80 ms) within ±0.7 s.
3. No quiet run nearby and the content is needed → keep the cut and add a 3-frame audio fade on that edge.
4. Outside > -30 dB at the last piece = the ending is clipped → extend.
5. After any V1 change, run `pipeline/ripple_retime.py` so B-roll, graphics, SFX and captions move with their words.

## 7. Mistakes made in test-01 → the check that now prevents each
| Mistake | Cost | Prevention (do this by default) |
|---|---|---|
| Trusted ChatCut `clean_script` on Tamil | 55 s of real speech cut | Energy-based pauses only; loudness check of every removed range |
| Assumed Whisper would transcribe Tanglish | 26 min download + 5 min run, 4/11 takes unusable | Whisper for timings only; words come from a Gemini pass or the creator's script |
| Tried a caption template without checking frames first | One wasted round | Default to the proven caption style; render 6 frames after any style change |
| Placed graphics at fixed screen spots without checking the face | "90" covered the mouth | Keyword graphics at `anchorY` ≥ 960 (chest); render the first frame of every graphic |
| Changed a graphic's font without checking its fitting code | Inter thin and overflowing | Use the saved Inter template; when changing a library graphic's font, read how its code measures text |
| Used IDs from a `validateOnly` run | A batch was rejected | Re-read the timeline after commit |
| Fixed SFX durations | Two failed batches, one collision | Natural length, round-robin over 4 tracks |
| Overlay clip (subscribe button) placed without previewing its motion | Washed-out pink box | Preview the stock clip's middle and end frames before keying |
| Graphics only in the first half | Second half felt flat (Hirthick) | Density rule: a keyword graphic every ~5–8 s for the whole video |
| Cuts snapped to the lowest point within ±0.35 s, even when that point wasn't quiet | 4 edges on soft speech | Cut quality gate §2b |
| Worked while ChatCut auto-updated | ~10 min of hung calls | Check for `ChatCut Setup*` before starting |

## 6. Verification habits (learned the hard way)
- IDs from a `validateOnly` call are not real; re-read the timeline after committing.
- An odd-looking preview frame can be a renderer glitch: re-render a range before "fixing" it (test-01: titles looked clipped in one batch, fine in the next).
- Before a session, check for a running `ChatCut Setup*` process (auto-update); calls slow down to ~25 s and can hang during it.
- After every layer, render 4–6 frames and look at them. Never write a score or "done" without frames.

---
_Last updated by run test-01 (2026-12-01)._
