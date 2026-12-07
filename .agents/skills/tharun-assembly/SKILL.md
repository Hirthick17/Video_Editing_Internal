---
name: tharun-assembly
description: Phase 5 of the Tharun Speaks pipeline. Use to build or update the live ChatCut Desktop timeline from the draft EDL through the Antigravity MCP plugin using the six-step safe protocol (lease lock, read-before-write, rollback snapshot, idempotent batch write, read-after-write reconcile, lock release). Respects locked items and writes the final 05_edl.json.
---

# Live ChatCut Assembly (Phase 5)

Inputs: `04_edl.draft.json`, `03_captions.*`, `03_subtitle_payload.json`, `02_assets.json`. Track layout and ChatCut mapping: `resources/track_map.md`.

## Before the first tool call
List the Antigravity MCP plugin's tools and **read their schemas** (`edit_item`, `edit_captions`, `manage_template`, `duplicate_project`, `target_project`, plus the editor-lock tool). Use the exact parameter names the schemas expose. Never guess parameters; if a needed operation has no tool, stop and report it.

## Six-step safe protocol (never reorder)
1. **Lease lock** — acquire the SQLite-backed editor lock. If held, wait/report; never force.
2. **Read-before-write** — query the active project and timeline revision. Confirm it is the intended project.
3. **Rollback snapshot** — `duplicate_project` as a restore point; log the snapshot ID (`[PROJECT]`).
4. **Idempotent batch write** — `edit_item` adds/deletes (batched), `edit_captions` for subtitles, `manage_template` for motion graphics. Idempotent means: re-running yields the same timeline; items flagged `locked` in the previous `05_edl.json` are **skipped** (not moved, restyled or deleted).
5. **Read-after-write reconcile** — read the timeline back and compare with the EDL: item counts per track, each item's start/end within ±1 frame, V1 contiguous with no gaps, zero `.svg`, stock ≤ cap, canvas 1080×1920 @ 30. Fix and re-reconcile (max `quality.max_autofix_iterations`).
6. **Release lock & focus** — `target_project` with `openWindow=True`.

## Placement notes
- Frame → microseconds: `µs = frame / canvas.fps × 1,000,000`. V1 `sourceIn` = the cut's start position in the source clip (not a fixed 2 s stride).
- `punch_scale` on a V1 cut → a scale keyframe on that clip (alternating 0.98/1.02 per `cadence.punch_in`).
- Motion graphics only via `manage_template` with `library:motion-graphic:*` IDs. Never simulate one with a moving raw recording or SVG.
- Label each created item with its EDL ID (e.g. `V1-C07`) if ChatCut supports item labels/notes; otherwise the EDL is the only ID map — say so in the hand-off.
- Music `A2`: one continuous bed; apply ducking keyframes per `audio.*` and **verify they exist** on read-back.

## Output
`05_edl.json` = the draft EDL updated with real ChatCut item references (add `chatcut_ref` per item), no `TBD_*` left, `locked` flags preserved. Add a short reconciliation block to the log (`[EDIT]`).

## Gate
- [ ] Reconciliation clean (list any ±1-frame deviations)
- [ ] No placeholders remaining
- [ ] Snapshot ID and lock release logged
