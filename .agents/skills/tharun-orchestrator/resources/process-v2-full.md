# Tharun Speaks Video Editing — Agentic Template & Fine-Tuning SOP (process.md)

> **Document Version:** 2.0.0 (supersedes 1.0.0 — see Appendix C for what changed and why)
> **Target Platform:** ChatCut Desktop + Antigravity MCP Plugin + Python Automation Engine
> **Applies to:** Every new video idea / editing prompt (YouTube Shorts, 9:16, ~20–60 s)
> **Calibrated against:** The creator's own project timeline (two screenshots, Appendix A)

---

## 0. Read This First (60-second orientation)

This file has **two readers** and one job: make the AI's first draft land *close enough* that the human only fine-tunes, never rebuilds.

| Reader | Reads | Does |
| :--- | :--- | :--- |
| **Agent** | §2 (config) → §4–§8 (rules) → §9 (assembly) | Builds the timeline strictly from `STYLE_CONFIG`; emits an EDL sidecar; never overwrites locked items. |
| **Human editor** | §2 (config) → §10 (tuning loop) → Appendix B | Changes a number in config *or* issues an ID-based delta ("move `V1-C07` +0.2 s"); locks what is final. |

**The three structural ideas that make this fine-tunable (one-time setup, reused forever):**

1. **One source of truth.** Every tunable number lives in `STYLE_CONFIG` (§2). Prose sections *reference* config keys; they do not restate numbers. Tuning = editing one value.
2. **Every timeline item has an ID and a provenance.** Each clip, caption, overlay and SFX gets a stable ID plus the config rule that created it (§9.2). The human can trace any "wrong" element back to the exact knob.
3. **Lock + delta, never regenerate.** Human-touched items carry a lock; re-runs apply deltas and skip locks (§10). Good deltas get promoted into config so the template improves each video.

---

## 1. First Principles — Why These Rules Exist

**Goal (irreducible):** maximize the time a viewer's attention stays on the video. Everything below is derived from that, not from "that's how Tharun does it."

Attention on a Short behaves like a moving body. Newton's laws give a usable design model (an engineering analogy that turns into measurable rules, not a physics claim):

| Law | Applied to a Short | Rule it produces | Config keys |
| :--- | :--- | :--- | :--- |
| **1 — Inertia** | A viewer's default state is *keep moving* (swipe, drift). It only changes under an external force. Time without an interrupt = unopposed drift. | A **pattern interrupt** (cut, punch-in, overlay, motion graphic, SFX) must occur inside every `max_gap_without_interrupt_s` window. | `cadence.*` |
| **2 — F = m·a** | The force must match the attention change needed. Hook zone = highest swipe risk = strongest force. Mid-video = lighter touches. All on-screen motion must also follow real constant-force motion: **ease-out when arriving** (decelerate into rest), **ease-in when leaving** (accelerate away). Linear motion looks mechanical. | Force levels 1–5 per event; high-force events are capped per 10 s; no linear easing anywhere. | `intensity.*`, `captions.animation.*` |
| **3 — Action / Reaction** | Every visual action needs an equal, opposite audio reaction, or the cut feels unmotivated. | **SFX are event-bound, not clock-bound**: cut / overlay-in / hook / emphasis → paired sound within ±`pair_tolerance_frames`. Orphan SFX are defects. Same law governs the workflow: every AI action has a human reaction point (§10). | `sfx.*` |
| **Momentum budget** (corollary) | Spend all force in the hook and nothing is left for the call to action. | Reserve at least one high-force event for the CTA (riser + pill + final whoosh). | `intensity.reserve_for_cta` |

**Typography first** (retained from v1): captions carry the comprehension load, so they are specified more tightly than anything else.

---

## 2. `STYLE_CONFIG` — Single Source of Truth

> Edit values here. Keys marked `# NEW` were added in v2.0 (reference-derived or first-principles additions). Keys marked `# v1` are unchanged from the 1.0.0 SOP.

```yaml
meta:
  style_name: "tharun_speaks"
  config_version: "2.0.0"
  log_path: "c:/Users/hirth/hirthick-professional/video-editor/video-automation-log.md"

canvas:                                   # v1
  width: 1080
  height: 1920
  fps: 30

duration:
  target_s: 35                            # NEW: reference timeline runs ~35 s (v1 forced 30/60)
  allowed_range_s: [20, 60]

beats:                                    # NEW: % of duration, so 30/35/60 s all scale
  hook:     [0.00, 0.17]
  friction: [0.17, 0.40]
  pivot:    [0.40, 0.60]
  proof:    [0.60, 0.80]
  cta:      [0.80, 1.00]

cadence:
  target_cut_interval_s: 2.0              # v1
  hook_interval_s: 0.8                    # NEW: micro-cuts in first hook_zone_pct (ref: 0.5–1 s clips at open)
  hook_zone_pct: 0.06
  clip_len_s: {min: 0.5, max: 4.0}        # NEW
  long_hold_max_s: 7.5                    # NEW: allowed only if covered by overlay or punch-in (ref has 6–7.5 s takes)
  interval_jitter_pct: 30                 # NEW: reference is not metronomic
  cut_snap: "nearest_word_boundary"       # NEW: never cut mid-word
  cut_snap_window_s: 0.4
  max_gap_without_interrupt_s: 4.0        # NEW (Law 1)
  punch_in: {enabled: true, scale_from: 0.98, scale_to: 1.02, alternate_per_cut: true}   # v1

captions:                                 # v1 unless marked
  chunk_words: 3
  remainder_rule: "final_card_may_have_1_or_2_words"   # NEW
  font: {family: "Inter", weight: 800, size: 0.065, letter_spacing: -4.2}
  color: "#FFFFFF"
  stroke: {color: "#000000", width_px: 4}
  shadow: "0px 4px 12px rgba(0,0,0,0.9)"
  align: "center"
  vertical_align: "flex-end"
  safe_margin_bottom_px: 120
  case: "sentence_or_smart_title"         # never ALL-CAPS walls
  active_token_color: "#BF40BF"           # alt: "#25D366" / "#00E676"
  reveal: {mode: "progressive", unit: "word"}
  animation:
    enter: {duration_ms: 120, easing: "ease-out", from: {opacity: 0, scale: 0.9, translate_y: "0.15em"}}
    exit:  {duration_ms: 80,  easing: "ease-in",  to:   {opacity: 0, scale: 0.95}}
  sync_offset_ms: 0                       # NEW: nudge captions vs. voice
  min_coverage_of_speech_pct: 95          # NEW

overlays:
  proof:                                  # NEW: reference uses real screenshots / WhatsApp / screen recordings
    count_per_35s: [3, 5]
    len_s: [1.0, 2.5]
    allowed_sources: ["own_screenshot", "own_screen_recording", "own_chat_capture"]
  montage:                                # NEW: ~4 s rapid-still burst before CTA (ref ≈ 27–31 s of 35 s)
    enabled: true
    start_pct: 0.77
    len_s: 4.0
    stills: 5
  stock: {max_clips: 2, sources: ["pexels", "pixabay"]}   # v1
  forbidden: ["raw_svg", "ai_diffusion_imagery", "moving_raw_recording_as_graphic"]  # v1
  motion_graphics:                        # v1 placement, now % based
    cta_pill_template: "library:motion-graphic:08aeec62-dffe-4973-b1da-b9bddd492d63"
    hook_title:        {window_pct: [0.00, 0.09]}
    section_header:    {window_pct: [0.34, 0.40]}
    cta_pill:          {window_pct: [0.63, 0.74]}

sfx:                                      # event-bound (Law 3)
  pair_tolerance_frames: 2
  lead_frames: 0                          # NEW knob: negative = sound leads the picture
  density_per_10s: [2, 4]                 # NEW (ref ≈ 8–10 hits in ~34 s)
  min_spacing_s: 0.4
  events:                                 # IDs carried from v1; re-verify in library before first run
    hook_open:        "library:sound:taiko-hit"
    overlay_in:       "library:sound:simple-whoosh"
    problem_statement:"library:sound:record-scratch-stop"
    message_event:    "library:sound:phone-notification-ping"
    success_event:    "library:sound:sent-message-ping"
    pre_cta_riser:    "library:sound:sharp-bass-riser"     # starts cta_start - 2.0 s
    final_transition: "library:sound:simple-whoosh"
    screenshot_flash: "library:sound:<flash-id-TBD>"       # NEW: reference has a "Flash" cue at first screenshot

audio:
  voice_db: 0                             # v1
  music_duck_db: -18                      # v1 (= 0.125 gain)
  music_pause_db: -9                      # v1
  duck_attack_ms: 80                      # NEW
  duck_release_ms: 300                    # NEW
  music_source_rule: "licensed_or_library_only"   # NEW: see Appendix B, Q5

intensity:                                # NEW (Law 2): 1 = light, 5 = hard
  hook: 5
  friction: 3
  pivot: 4
  proof: 3
  cta: 5
  max_level5_per_10s: 2
  reserve_for_cta: true

quality:
  style_pass_score: 8.5                   # v1
  max_autofix_iterations: 2               # NEW: bounded loop, then human gate

tuning:
  lock_marker: "LOCK"                     # NEW: item label suffix / EDL flag
  promote_after_n_videos: 2               # NEW
```

---

## 3. Timeline Architecture (calibrated to the reference project)

Canvas and rules per `canvas.*`. Track order is **top → bottom as it appears in the reference timeline**.

| Track | Name | Holds | Reference observation | Governing config |
| :--- | :--- | :--- | :--- | :--- |
| `OV-M` | **Proof montage** | Rapid stills / thumbnails burst | One ~4 s cluster of small clips at ≈ 27–31 s | `overlays.montage` |
| `TXT-3` | **CTA / emphasis words** | Large pill-style words | Three larger blocks at ≈ 32–35 s | `captions.*`, `overlays.motion_graphics` |
| `TXT-2` | **Keyword / hook text** | Emphasis text, MG-style text templates | Present as a track; empty or sparse in screenshots (see Appendix B, Q2) | `overlays.motion_graphics` |
| `TXT-1` | **Main captions** | 3-word kinetic captions | Dense short blocks, ≈ 0.5–0.8 s each | `captions.*` |
| `OV-P` | **Proof overlays** | Screenshots, WhatsApp capture, screen recording, red social-post screenshot | 3–4 clips, 1–2.5 s each, in hook and mechanism zones | `overlays.proof` |
| `V1` | **Primary video** | Talking head (MCU/CU) | ≈ 11–12 clips in ~34 s, 0.5–7.5 s long | `cadence.*` |
| `A1` | **Voice** | Spoken dialogue | **Embedded in V1 clips** — no separate track in reference | `audio.voice_db` |
| `A2` | **Music** | One continuous bed across full duration | Single file, entire length | `audio.music_*` |
| `A3` | **SFX** | Event-bound hits | ≈ 8–10 hits, aligned to cuts and overlay in/out | `sfx.*` |

**Hard rules (all retained from v1):** zero raw SVGs on video tracks; zero AI-diffusion imagery; stock ≤ `overlays.stock.max_clips`; motion graphics only from ChatCut library templates via `manage_template`; never use a moving raw recording as a stand-in for a motion graphic.

---

## 4. Pacing & Interrupt Grid (Law 1)

1. **Build the beat map** from `beats.*` × `duration.target_s`. All later placements are percentages of this map, never hard-coded seconds.
2. **Cut generation on `V1`:**
   - Base interval = `cadence.target_cut_interval_s`, jittered ± `interval_jitter_pct`.
   - In the first `hook_zone_pct` of the video, use `cadence.hook_interval_s`.
   - Snap each proposed cut to the nearest word boundary within `cut_snap_window_s` (from Phase 3 word timestamps).
   - Clip length must stay inside `clip_len_s`. A clip up to `long_hold_max_s` is allowed **only if** an overlay or punch-in covers it.
   - Alternate punch-in scale per cut if `punch_in.alternate_per_cut`.
3. **Interrupt audit:** scan the finished timeline; if any window longer than `max_gap_without_interrupt_s` contains no cut / punch-in / overlay / MG / caption emphasis, insert the lightest qualifying interrupt (usually a punch-in) and log it.
4. **Intensity pass (Law 2):** assign each event a force level from `intensity.<beat>`; enforce `max_level5_per_10s`; keep one level-5 event free for the CTA when `reserve_for_cta`.

---

## 5. Kinetic Captions (all numbers from `captions.*`)

### 5.1 Chunking
```python
chunk = CFG.captions.chunk_words              # 3
cards = []
for i in range(0, len(words), chunk):
    group = words[i:i + chunk]
    cards.append((group[0].start_s + offset, group[-1].end_s + offset, " ".join(w.word for w in group)))
# remainder_rule: a trailing group of 1–2 words becomes the final card
```
Cards are monotonic and non-overlapping; each starts on its first word's start and ends on its last word's end.

### 5.2 Motion
Active word highlighted in `active_token_color`; progressive per-word reveal; enter = ease-out (decelerates into rest), exit = ease-in (accelerates away). Transitions must track speech tempo with no trailing lag.

### 5.3 ChatCut subtitle payload
Generate from config; never hand-edit the JSON (edit config instead).
```json
{
  "fontFamily": "{captions.font.family}",
  "fontSize": "{captions.font.size}",
  "fontStyle": {"weight": "{captions.font.weight}"},
  "letterSpacing": "{captions.font.letter_spacing}",
  "color": "{captions.color}",
  "strokeColor": "{captions.stroke.color}",
  "strokeWidth": "{captions.stroke.width_px}",
  "textShadow": "{captions.shadow}",
  "align": "{captions.align}",
  "verticalAlign": "{captions.vertical_align}",
  "activeToken": {"color": "{captions.active_token_color}", "background": null},
  "reveal": {"mode": "progressive", "unit": "word"},
  "token": {"animation": {
    "enter": {"durationMs": 120, "easing": "ease-out",
      "keyframes": [{"offset": 0, "opacity": 0, "transform": {"scale": 0.9, "translateY": "0.15em"}},
                    {"offset": 1, "opacity": 1, "transform": {"scale": 1.0, "translateY": "0em"}}]},
    "exit": {"durationMs": 80, "easing": "ease-in",
      "keyframes": [{"offset": 0, "opacity": 1, "transform": {"scale": 1.0}},
                    {"offset": 1, "opacity": 0, "transform": {"scale": 0.95}}]}
  }}
}
```
(Values shown are the current defaults rendered from §2.)

### 5.4 Track usage
`TXT-1` = every 3-word card. `TXT-2` = hook/keyword emphasis. `TXT-3` = CTA words in the final beat. The same words may appear on `TXT-1` and `TXT-3` during the CTA (as in the reference).

---

## 6. Overlays & Native Motion Graphics

- **Proof overlays (`OV-P`):** real, user-owned captures only (`overlays.proof.allowed_sources`). Place at problem statement, message/notification moments, and mechanism proof. Each is paired with an SFX (`overlay_in`, `message_event`, or `screenshot_flash`).
- **Montage (`OV-M`):** one rapid-still burst per `overlays.montage`, ending where the CTA begins.
- **Motion graphics:** only `library:motion-graphic:*` templates via `manage_template`. Windows come from `overlays.motion_graphics.*window_pct` (hook title, section header, CTA pill).
- **Stock:** ≤ 2 clips, Pexels/Pixabay only, never replacing a proof overlay when a real capture exists.
- **Forbidden:** per `overlays.forbidden`.

---

## 7. Sound Design (Law 3 — event-bound)

SFX are generated **from events**, not from a clock table. Procedure:

1. Collect events: `hook_open`, every `overlay_in`, every cut that crosses a beat boundary, `problem_statement`, `message_event`, `success_event`, `pre_cta_riser`, `final_transition`.
2. Map each to its asset in `sfx.events`; place at `event_frame + lead_frames`.
3. Enforce `density_per_10s` and `min_spacing_s` by dropping the lowest-intensity events first (never drop `hook_open`, `pre_cta_riser`, `final_transition`).
4. **Pairing audit:** every SFX must have a parent event within `pair_tolerance_frames`; every `overlay_in` and `hook_open` must have an SFX. Orphans in either direction are defects.
5. **Music (`A2`):** one continuous bed; duck to `music_duck_db` under speech with `duck_attack_ms` / `duck_release_ms`; rise to `music_pause_db` in intentional pauses. Verify ducking keyframes exist (see Appendix B, Q4).

---

## 8. Pipeline — 7 Phases with Explicit Inputs, Outputs and Gates

| # | Phase | Input | Output artifact | Exit gate |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **Idea intake & beat script** | Video idea / script | `01_script.md`: 5 beats with camera cue (MCU/CU), gesture, punch-in plan | Beats cover `beats.*`; hook states value within first 2.5 s |
| 2 | **Asset pooling & provenance** | Raw footage, captures, music | `02_assets.json` with SHA-256 manifest | No SVG, no AI imagery, stock ≤ 2, music license rule satisfied |
| 3 | **Word-timed transcript & captions** | Voice audio | `03_words.json`, `03_captions.srt` | Monotonic timestamps; chunking per §5.1 |
| 4 | **Editorial grid** | Beat map + words + assets | `04_grid.json` (cuts, overlays, MG, SFX events, intensity) | Interrupt audit and pairing audit pass on paper |
| 5 | **Live assembly** | `04_grid.json` | Timeline in ChatCut + `05_edl.json` (§9.2) | Read-after-write reconciliation clean |
| 6 | **Dual critique** | Timeline + EDL | `06_report.md` (§11) | All checks green and style ≥ `style_pass_score`, or `max_autofix_iterations` reached → human gate |
| 7 | **Export & publishing package** | Approved timeline | MP4 + `07_publish.md` | Creator sign-off recorded |

**Phase 1 notes (retained):** director guidance per cut (framing, `punch_in`, gesture). Beat intents: Hook = high energy, direct eye contact; Friction = frustration, gestures; Pivot = product reveal, clarity; Proof = live demonstration; CTA = actionable close.

**Phase 7 package (retained):** 3 title options; 2-paragraph SEO description with timestamps and hashtags (`#shorts #tech #productivity`); pinned comment question; thumbnail timestamp (usually 0.8–1.4 s). Render: 1080×1920, `libx264`, `aac`, 30 FPS.

---

## 9. Live Assembly Protocol & Traceability

### 9.1 Six-step safe protocol (retained)
```
1. Lease lock acquisition      (SQLite-backed editor lock)
2. Read-before-write           (active project + timeline revision)
3. Rollback snapshot           (duplicate_project as restore point)
4. Idempotent batch write      (edit_item adds/deletes; edit_captions)
5. Read-after-write reconcile  (track counts, clips, zero SVG, zero drift)
6. Lock release & focus        (target_project, openWindow=True)
```
Step 4 is **idempotent with respect to locks**: items flagged `locked` in the previous EDL are skipped, not deleted or moved.

### 9.2 Item IDs and the EDL sidecar
**ID format:** `{TRACK}-{KIND}{NN}` — `V1-C07` (7th V1 cut), `OV-P02`, `TXT1-W014`, `A3-S05`, `OV-M01`.
Write the ID into the item's label/notes if ChatCut supports it; always write it into `05_edl.json`:

```json
{
  "id": "V1-C07",
  "track": "V1",
  "start_f": 262, "end_f": 331,
  "source": "video_20250825_212145.mp4",
  "created_by_rule": "cadence.target_cut_interval_s + cut_snap",
  "beat": "friction",
  "intensity": 3,
  "locked": false
}
```
`created_by_rule` is the key field: it tells the human **which knob to turn** if the item is wrong.

---

## 10. Fine-Tuning Layer (the human's workflow)

### 10.1 Loop
```
AI draft ──► human review ──► deltas (by ID or config edit) ──► agent applies + locks ──► re-critique
                                                         │
                                  same delta in ≥ N videos ──► promote into STYLE_CONFIG
```
Every AI action has a human reaction point (Law 3 applied to the workflow).

### 10.2 Two ways to tune
- **Global:** edit a value in §2 → agent regenerates *unlocked* items only.
- **Local:** issue an ID-based delta, e.g. `V1-C07 +0.2s`, `OV-P02 len 1.4s`, `A3-S05 delete`, `TXT1-W014 text "Still manual?"`. Agent applies it, sets `locked: true`, and logs `[TUNE]`.

### 10.3 Symptom → knob table
| What you feel | Likely cause | Turn this | Direction |
| :--- | :--- | :--- | :--- |
| Too frantic | Cuts too dense | `cadence.target_cut_interval_s` | 2.0 → 2.5 |
| Middle feels slow | Long uninterrupted stretch | `cadence.max_gap_without_interrupt_s` or add `overlays.proof` | lower / +1 overlay |
| Cuts feel robotic | Metronomic rhythm | `cadence.interval_jitter_pct` | raise |
| Cut lands mid-word | Snap too weak | `cadence.cut_snap_window_s` | raise |
| Hook doesn't grab | Weak first seconds | `cadence.hook_interval_s`, `intensity.hook`, hook MG | lower / 5 / enable |
| Captions lag the voice | Offset | `captions.sync_offset_ms` | −40 and retest |
| Captions hard to read | Contrast / size | `captions.font.size`, `captions.stroke.width_px` | raise |
| Sound feels cluttered | Too many hits | `sfx.density_per_10s`, `sfx.min_spacing_s` | lower / raise |
| Music fights voice | Duck too shallow | `audio.music_duck_db` | −18 → −20 |
| Ending feels flat | Momentum spent early | `intensity.reserve_for_cta`, riser, `overlays.montage` | true / enable |

### 10.4 Rules for the agent on re-runs
1. Never move, delete or restyle an item with `locked: true`.
2. Never apply a global config change to locked items; report which items were skipped.
3. Every delta must be logged with before → after values.
4. If the same delta appears in `tuning.promote_after_n_videos` videos, propose a config change (bump `config_version`, e.g. 2.0.0 → 2.1.0) and wait for approval.

---

## 11. Quality Critique (measurable; unchecked by default)

> v1 shipped with boxes pre-ticked. In v2 every box starts empty and must be filled by a measured value in `06_report.md`.

### 11.1 Technical checklist
- [ ] Duration = `duration.target_s × fps` frames, zero gaps on `V1`, zero same-track overlaps
- [ ] 1080×1920 at 30.0 FPS
- [ ] V1 clip lengths inside `clip_len_s` (exceptions listed with their covering overlay)
- [ ] ≥ 90% of cuts snapped to a word boundary
- [ ] Max interrupt gap ≤ `max_gap_without_interrupt_s`
- [ ] Caption coverage ≥ `min_coverage_of_speech_pct`; bottom margin ≥ `safe_margin_bottom_px`
- [ ] Pairing audit: orphan SFX = 0, unpaired `overlay_in`/`hook_open` = 0
- [ ] Audio: voice 0 dB, music at ducked level under speech, no clipping
- [ ] Stock ≤ 2; SVG = 0; AI imagery = 0; music license rule satisfied

### 11.2 Style scorecard (pass ≥ `style_pass_score`; each score must cite a measured value)
| Dimension | Evidence the score must cite |
| :--- | :--- |
| Hook quality | Time to first value statement; hook intensity events |
| Cut rhythm | Mean/median clip length, jitter, longest hold |
| Caption energy | Font spec match, chunk compliance, sync offset |
| Motion-graphics relevance | Templates used vs. windows, clutter count |
| Sound impact | Pairing audit result, density per 10 s |

Any dimension < 7 → auto-fix pass (max `max_autofix_iterations`), then hand to the human gate — no endless loops.

---

## 12. Logging & Audit Contract (`video-automation-log.md`)

Append every step using these tags:
`[DECISION]` creative/architectural choices · `[TOOL_ACCESS]` MCP/CLI calls (`edit_item`, `edit_captions`, `manage_template`) · `[COMMAND]` terminal scripts · `[PROJECT]` project/timeline/asset IDs · `[EDIT]` timeline changes · `[EXPORT]` render telemetry and checksums · **`[TUNE]`** *(new)* human deltas as `ID: before → after (reason)`.

---

## 13. Agent Quick-Start (per new prompt)

1. State you are operating under `process.md v2.0` with `STYLE_CONFIG` loaded; do **not** ask basic questions.
2. Phase 1: propose the 5-beat script (camera cues, punch-ins) scaled to `duration.target_s`.
3. Phases 2–4: pool assets, transcribe, chunk captions, build the grid from config.
4. Phase 5: assemble under the six-step protocol; write `05_edl.json` with IDs and `created_by_rule`.
5. Phase 6: run measurable critique; fix up to `max_autofix_iterations`.
6. Hand the human: the report, the EDL, and the symptom → knob table. Await deltas; apply by ID; lock; log `[TUNE]`.

---

## Appendix A — Reference Timeline Calibration

Measured from two screenshots (pixel → seconds at ≈ 27.7 px/s; accuracy about ±0.3 s). The two screenshots differ slightly (e.g., the red screenshot clip sits at ≈ 0 s in one and ≈ 2.6 s in the other), so they were treated as two states of the same project and merged.

| Element | Observation |
| :--- | :--- |
| Total length | ≈ 35 s |
| `V1` cuts | ≈ 11–12 clips; approx. lengths 0.9, 0.6, 1.8, 3.5, 2.4, 6.3, 2.2, 4.3, 7.5, then ≈ 2.7 s tail; **median ≈ 2.4–3.5 s, not a fixed 2.0 s** |
| Opening | Micro-cuts under 1 s in the first ≈ 2 s |
| Proof overlays | Red social screenshot ≈ 1.1 s; WhatsApp capture ≈ 2.3 s at ≈ 5.1 s; screen recording ≈ 2.5 s at ≈ 13.9 s |
| Montage | ≈ 4 s cluster of small stills at ≈ 27–31 s |
| `TXT-1` captions | Dense blocks at ≈ 0–3.6 s, one at ≈ 17 s, dense again ≈ 31–36 s (see Q1) |
| `TXT-3` words | Three larger blocks at ≈ 32–35 s |
| SFX | ≈ 8–10 hits including a "Flash" cue at ≈ 4 s; hits coincide with overlay in/out and V1 cuts |
| Music | One file across the whole timeline; waveform looks uniform (no visible ducking) |

## Appendix B — Open Questions for the Creator (answers tighten the config)

1. **Captions:** they appear only at ≈ 0–3.6 s, ≈ 17 s and ≈ 31–36 s. Is that intentional (captions only at key moments) or a partial AI pass? Template assumes full coverage (`min_coverage_of_speech_pct: 95`).
2. **`TXT-2` and the block with an icon at ≈ 17 s:** keyword text, a motion-graphic template, or something else? Also: are motion graphics meant to ride on text tracks (as it appears) or on a dedicated track (as v1 assumed)?
3. **Which screenshot is the "golden" state** if the two differ?
4. **Ducking:** is the music waveform uniform because ducking isn't applied, or because it is applied via keyframes not visible in the screenshot?
5. **Music source:** the file name carries a video-ID suffix typical of a downloaded video. For monetized Shorts, is it licensed or from a cleared library?
6. **Strict 2.0 s vs. the reference's ≈ 2.5–3.5 s median:** keep 2.0 as the target with jitter (current default) or shift to ≈ 2.5?
7. **SFX asset IDs** (including the "Flash" cue) were carried from v1 or are TBD — confirm against the ChatCut library.

## Appendix C — Changelog 1.0.0 → 2.0.0

| Change | Why (first principle) |
| :--- | :--- |
| Added `STYLE_CONFIG`; prose now references keys | One setup, many tunes; fine-tuning no longer means rewriting the SOP |
| Hard-coded seconds → beat percentages | Same template works at 20, 35 or 60 s |
| Strict 2.0 s cuts → target + jitter + hook micro-cuts + word-boundary snap + long-hold exception | Matches the reference's non-uniform rhythm; avoids mid-word cuts that hurt comprehension |
| Clock-based SFX table → event-bound SFX with pairing audit | Law 3: every visual action needs its audio reaction |
| Added interrupt-gap rule and intensity levels | Laws 1 and 2 made measurable |
| Tracks re-mapped to the reference (OV-M, TXT-1/2/3, OV-P; voice embedded in V1) | v1 described a layout the real project does not use |
| B-roll rule → proof overlays of real captures + montage; stock cap kept | Reference uses authentic captures, not stock |
| Added item IDs, EDL sidecar, lock/delta workflow, symptom→knob table, `[TUNE]` log tag | Lets the human adjust AI output instead of restarting |
| Pre-ticked QA boxes → empty boxes with measured evidence; bounded auto-fix loop | A checklist that starts "passed" proves nothing; loops must terminate |
| "5-cut script" → "5-beat script" | Beats ≠ cuts; at 2 s pacing there are ~15 cuts |
| Phase table with inputs/outputs/gates | Each phase is verifiable and resumable |

## Appendix D — Foundation Prompt Log (preserved from v1)

```text
[PROMPT LOG: CREATOR EDITORIAL INSTRUCTIONS]
1. "add captions in tharun speaks format editing"
2. "Add motion graphics and instant clip-cut for every 2 seconds you can add videos, soundeffects suitable based on tharun speaks, you need to use the motion graphics only from templates available in the chatcut application instead of simple recording moving in the video, understand sample timelines from this video and edit"
3. "maintain inter font letter spacing -4.2"
4. "three words per sentence and each with smooth ease in and ease out with minimal transition duration matching the word in the caption and also the content voice speaking in the background"
```
