# Run log: test-01 "I Wasted 90 Days on YouTube" (re-edit of existing footage)

ChatCut project: `TEST-01 90 Days Mistakes (Tharun-style edit)` · id `c0a829ec-72c5-4553-aff1-9fdecb0dd720` · timeline `946a1a6c`
Footage: `D:\Hirthick's_vision\Mistakes_By_me\` (11 talking-head takes, 4 B-roll, old final as hidden reference)
Goal: ~60 s Tharun-style Short on the ChatCut timeline, free features only, Tanglish captions of exact words.

Each step records: time (IST), agent minutes, decision, why, outcome (verified), and whether it becomes a playbook rule.
"Once" = one-time setup cost that later videos skip.

| # | Time | Step | Agent min | Decision | Why | Verified outcome | Playbook? |
|---|---|---|---|---|---|---|---|
| 1 | 11:55 | Connect ChatCut | 8 (once) | Native MCP link dead after a Desktop update → use the ChatCut CLI route | `chatcut doctor` showed Desktop and MCP healthy; only this session's link was stale | `read_billing` via CLI in 3 s | Yes §0 |
| 2 | 12:00 | Cost check | 3 (once) | Proceed: free plan suffices | Docs: editing, transcription, captions, local export = 0 credits; account has 3 credits, no membership | 0 credits used so far | Yes §0 |
| 3 | 12:02 | Survey footage | 2 | `inspect_asset sources` on the folder (no import) | One contact sheet classifies all 16 files | 11 A-roll, 2 office B-roll + keyboard, 1 screen rec, 1 old final | Yes (step) |
| 4 | 12:05 | Import | 3 | Link in place; A-roll transcribed, B-roll not, old final hidden | Keep C: free, keep the media pool clean | Project 9 MB on C:; 16 assets | Yes §0 |
| 5 | 12:07 | ChatCut ASR | 1 | Rejected for caption text | Loops ("இருக்கும் பரவாயில்லாம்" ×5) and formal Tamil; English words written in Tamil script | 11/11 transcripts complete but unusable for exact words | Yes §1 |
| 6 | 12:15 | Local Whisper | 6 + download (once) | faster-whisper large-v3 on RTX 2050, int8, VAD, no previous-text conditioning | Free, private, word timings; settings avoid the repetition loops | Libraries installed on D:; model download ~1 MB/s | Yes §1 |
| 7 | 12:28 | Rough assembly | 2 | 8 takes in story order; skipped 3 false starts (formal hook, "thiruppi sollalaam" restart, cut-off English line) | Last complete take per line | 208 s on V1 | Yes §2 |
| 8 | 12:30 | `clean_script` | 1 | **Reverted** | Loudness check of removed ranges: 55.5 s of real speech cut (ASR called it silence), CTA take dropped | Detected by `RMS > -30 dB` on removed ranges | **Yes: never use clean_script when ChatCut ASR is poor; verify every automatic cut** |
| 9 | 12:40 | Energy-based pause cut | 6 | `pipeline/energy_cut.py` (silencedetect -38 dB / 0.4 s, pad 0.12 s) | Language-independent; cannot drop words | 182.5 s, 48 clips, every take present | Yes §2 |
| 10 | 12:45 | Reference: own old edit | 2 | Baseline for comparison | Same metric as Tharun refs | 5.05 cuts/10 s, median 1.13 s, but dead gaps of 9 s, 10.5 s, 7 s | Yes (gap rule ≤3 s) |

| 11 | 12:50 | Stock B-roll | 6 | 6 Pixabay clips (calendar flip, late-night study, exhausted worker, pen + diary, camera, subscribe button) → D:, linked in ChatCut | Free licence, no attribution; Pexels returned nothing via ChatCut search | 10 B-roll assets with IDs | Yes §5 |
| 12 | 13:15 | Whisper run | 5 + 26 (once: download) | Ran large-v3 on GPU | | 306 s for 226 s of audio. **Garbage on 4 of 11 takes** (Cyrillic and Japanese hallucinations); good on hook, "lack of audience awareness", CTA | Yes §1: Whisper alone is not enough for phone-mic Tanglish |
| 13 | 13:25 | Read old final's captions | 4 | Contact sheets at 2 fps of the old final → Hirthick's own Tanglish spellings | Free, exact spellings for the story he already chose | Full story recovered (hook, 3 reasons, ending) | Yes (re-edits) |
| 14 | 13:35 | Align old final to raw takes | 3 + 5 compute | `pipeline/align_final_to_raw.py` (FFT cross-correlation, 1 s windows) | Gives exact source ranges without a transcript | 15 matched pieces, scores 0.42–0.95 | Yes (re-edits) |
| 15 | 13:40 | Cut list | 5 | 14 pieces, 65.3 s, cuts snapped to the quietest point within ±0.35 s; 112% punch-in on alternate same-take pieces; CTA take replaces the black "Thanks for watching" card; other creators' clips from the old edit dropped (copyright) | `pipeline/assemble_cut.py`, `runs/.../cut.json` | Computed offline | Yes §2 |
| 16 | 13:45 | ChatCut stalled | 10 waiting | Desktop auto-updated again (0.11.6) mid-session; calls slowed to 24 s and one hung | Wait for the update to exit, then retry | — | Yes §0: check for `ChatCut Setup*` before a session |

| 17 | — | A-roll on V1 | 3 | Replaced the 182 s rough cut with the 65.3 s cut (14 pieces) in one atomic edit | | Verified on timeline: 1960 frames, 14 clips | — |
| 18 | — | B-roll | 12 | 12 cutaways on V2 (picture only), 2 green-screen overlays on V3 with chroma mask (`#00FF00`, threshold 0.35, invert) | Interrupt gaps ≤ ~3 s | Calendar keyed cleanly over his head. Subscribe-button clip washed out → deleted | Yes §5 |
| 19 | — | Keyword graphics | 10 | Library MG "Electric Impact · Impact Word": counter mode for "0→90 DAYS" / "0→90 SUBSCRIBERS" on Whisper word timings (f41, f93); word mode for CONSISTENCY / SCRIPT / OVERHYPE with "MISTAKE 1/2/3" labels | Tharun's big-word beats, free | First "90" covered his mouth → anchorY 960; labels too long → shortened | Yes §3 |
| 20 | — | SFX | 8 | 17 library sounds bound to events; natural length, round-robin over A2–A5 | Library sound lengths vary 0.6–3.5 s; fixed durations failed twice, one track collided | 17 placed | Yes §4 |
| 21 | — | Captions | 15 | 56 Tanglish cards fused from old captions + ChatCut ASR + Whisper, timed to speech bursts. Kinetic Poster template rejected (serif, collided, missing words); custom style Inter 800, 72 px, white, shadow, yellow active word, progressive reveal. Cards under keyword titles hidden (12) | | Frames checked: on every speech frame, no overlap | Yes §3 |
| 22 | — | Mix | 6 | Dialogue Level on A1 (-30 dB, 3:1, +6), master Limiter (+0.5 dB, -1 dBFS), 7 hits lowered to -16/-18 dB | Was -22.2 LUFS with hits louder than voice | **-13.9 LUFS, peak -1.0 dBFS** | Yes §4 |
| 23 | — | Interrupt audit | 1 | Event list of cuts + overlays + titles | | Longest hold 3.8 s (old edit: 10.5 s) | — |

### Revision 2 (Hirthick's feedback: "editing very good; improve motion graphics, typography, add music, inspect cuts")
| # | Step | Decision | Verified outcome | Playbook? |
|---|---|---|---|---|
| 24 | Cut-boundary audit | Measured RMS 80 ms inside/150 ms outside every cut. 4 issues: piece starting on a word (-25 dB), soft-speech edges (-34 dB), CTA tail clipped | Re-snapped to true quiet runs (< -42 dB, ≥ 80 ms); 3-frame audio fades where no quiet point exists; CTA extended to 10.45 s | Yes §2 |
| 25 | Ripple | `pipeline/ripple_retime.py`: maps every non-A-roll item and caption through the source time of the A-roll under it | 11 items + caption cards moved with their words | Yes §2 |
| 26 | Graphics font | Anton → Inter. Plain Inter rendered thin and overflowed (template fits with Anton metrics on a 1920 canvas). Patched the project copy's code: `fontWeight`, `widthScale`, `maxWidth`, `letterSpacing`, digit slots scale with `widthScale`, `labelWeight`, `labelLetterSpacing`, `labelShadow` | "SCRIPT WRITING" stacks on 2 lines inside the frame; counters' "90" no longer clipped; labels readable on the light wall | Yes §3; saved as template `f5f3ec09-5983-41fe-805c-ee11d67260c4` |
| 27 | Second-half graphics | +6: RANT OF 99%, 0→2 WEEKS OF SCRIPTING, WASTE (red), REPLICATE, MEDIUM / LEVEL VIDEO, AVOID (red); captions under them hidden | 11 graphics across 66 s (was 5, all in the first 45%) | Yes §3 |
| 28 | Captions | 72 → 96 px, letter spacing -0.02 → -0.04em, Inter 800, layout 40/1360/1000×240 | Larger and tighter, readable on B-roll | Yes §3 |
| 29 | Music | Freesound CC0 only (CC-BY-NC is not safe for a monetised channel). "Vanilla Lofi Beat" (CC0, id 691510, 3:04) from 20 s: soft build under the hook, beat from ~8 s, breakdown under mistake 3 + CTA. -12 dB, fades 15/45 frames | Music 13 dB under voice; mix **-14.2 LUFS**, peak -1.0 dBFS | Yes §4 |

Times after row 10 were not stamped live. Session ran 11:55–13:25 IST (90 min wall clock), including ~40 min waiting on two ChatCut auto-updates and the one-time Whisper download.

## Running totals
- Agent time: 90 min wall clock. Of that, about 40 min was one-time or waiting (setup, model download, ChatCut updates). The repeatable work was about 50 min.
- Hirthick time: 0 min so far. Review and caption fixes are next.
- ChatCut credits: 0 (balance still 3). Money: ₹0.
- Expected next video with the playbook: about 25–35 min of agent time, plus a text pass (Gemini or script) for exact captions.

## Open items for Hirthick
1. Caption text is a fusion, not a verified transcript. Check the cards in ChatCut's caption panel; one known gap is the video count in mistake 1 ("naa ivlo varaikum … panni irukan").
2. No background music: the old `bg-music.mp3` has an unknown licence. Pick from a free licensed library, or approve a track.
3. Export is local and free; it happens after Hirthick's OK.

## How this log is used
1. Every "Yes" row is copied into `playbooks/shorts.md`, so the next run applies it without re-deciding.
2. Steps that failed (row 8) become checks: the next run runs the check automatically instead of discovering the problem.
3. After 2–3 videos, per-step minutes give the real cost per video for the content system.
