---
name: tharun-editorial-grid
description: Phase 4 of the Tharun Speaks pipeline. Use to turn word timestamps plus the style config into the editorial grid and a draft EDL covering jittered word-snapped V1 cuts with punch-ins, proof overlays, montage, motion-graphic windows, event-bound SFX, intensity levels, and an interrupt-gap audit. Also use when pacing feels frantic, slow, or robotic.
---

# Editorial Grid → Draft EDL (Phase 4)

Config keys: `beats`, `cadence.*`, `overlays.*`, `sfx.*`, `intensity.*`.

## Run
```
python .agents/skills/tharun-editorial-grid/scripts/build_grid.py \
  --words video-projects/<slug>/03_words.json \
  --out video-projects/<slug>/ \
  [--duration <s>] [--seed 7] \
  [--markers video-projects/<slug>/markers.json] \
  [--overlays video-projects/<slug>/overlays.json]
```
Outputs `edl.json` (rename/store as `04_edl.draft.json`) and `grid_summary.json` (`04_grid_summary.json`).

## What the script does (and why)
| Step | Rule | Principle |
| :-- | :-- | :-- |
| V1 cuts | target interval ± jitter, micro-cuts in the hook zone, clip length clamped, **snapped to word gaps** | comprehension — never cut mid-word; reference rhythm is not metronomic |
| Proof overlays | anchored to cut starts in friction→proof beats, count/length from config | real captures as proof; overlay-in coincides with a cut |
| Montage | burst before the CTA | momentum into the CTA |
| MG windows | hook title, section header, CTA pill (fractions of duration) | template placement scales with length |
| SFX | generated from **events** (hook, overlay-in, problem statement, riser, final transition, your markers); density and spacing enforced; required events never dropped | action/reaction: every SFX has a `parent_id` |
| Intensity | by beat; level-5 events capped per 10 s outside hook/CTA/required; cuts carry `beat intensity − 2` (implementation choice) | F = m·a |
| Interrupt audit | inserts a `punch_in` if any gap exceeds `max_gap_without_interrupt_s` | inertia |

Seeded and deterministic: same inputs + seed → same EDL. Change the seed to get a different rhythm without touching config.

## What you (the agent) must still do
1. Replace every `TBD_*` source: assign the creator's real captures to `OV-P*`/`OV-M*` (pass `--overlays` in order, or edit the EDL), and pick MG templates via `manage_template` for `TXT2-M*` slots. List unresolved placeholders in your hand-off.
2. Create `markers.json` from the script's sound moments (message/success events) and re-run — the script cannot infer content.
3. Confirm the SFX asset IDs exist in the ChatCut library (`screenshot_flash` is `<flash-id-TBD>` until verified).
4. Check `grid_summary.json`: if mean clip length is far from `cadence.target_cut_interval_s`, tell the human which knob explains it (jitter, snapping window, hook interval) instead of silently re-seeding.

## Gate
- [ ] Interrupt audit shows no gap above the limit (`interrupt_punch_ins_added` reported)
- [ ] Every SFX has a parent; overlay-in events either have SFX or a logged density drop
- [ ] Placeholder list handed to `tharun-assembly`
