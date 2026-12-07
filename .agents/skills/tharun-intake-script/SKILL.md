---
name: tharun-intake-script
description: Phases 1-2 of the Tharun Speaks pipeline. Use when a new video idea or script arrives and needs a 5-beat director's script, plus when raw footage, own screenshots, screen recordings, music, or stock clips must be pooled, hashed, and checked against provenance guardrails (no SVG, no AI imagery, stock cap).
---

# Intake, Script & Asset Pooling (Phases 1–2)

Config: `../tharun-orchestrator/resources/style_config.yaml` (`duration`, `beats`, `cadence.punch_in`, `overlays`, `audio.music_source_rule`).

## Phase 1 — 5-beat director's script → `01_script.md`
1. Set duration = `duration.target_s` unless the user gave one inside `duration.allowed_range_s`.
2. Fill `resources/script_template.md`. Compute beat windows in seconds from `beats` × duration (never hard-code seconds).
3. Hook (first beat) must frame a high-tension problem or contrarian question and deliver value by 2.5 s.
4. Per beat give: camera framing (MCU/CU), punch-in plan (`cadence.punch_in`), gesture/energy note, and **proof captures needed** (which real screenshot/screen recording/chat capture belongs where).
5. Mark content-triggered sound moments for the grid: notification/message arrival, "sent" success, problem statement. These become `markers.json` in Phase 4 (`[{"t": <sec>, "event": "message_event"}]`).

## Phase 2 — asset pooling → `02_assets.json`
1. Put everything in `video-projects/<slug>/assets/`; stock clips in `assets/stock/`.
2. Run: `python .agents/skills/tharun-intake-script/scripts/hash_assets.py --dir video-projects/<slug>/assets --out video-projects/<slug>/02_assets.json`
3. Exit code 1 means a guardrail failed (SVG present, or stock > cap) — fix, do not bypass.
4. Resolve the `manual_checks` it prints: confirm the music is licensed or from a cleared library; confirm no AI-diffusion imagery by provenance (cannot be detected by hash).
5. Primary media must be the creator's authentic footage; stock is Pexels/Pixabay only, never replacing a proof capture the creator can supply.

## Gate (hand off to `tharun-captions`)
- [ ] Beat script covers every beat window; hook value ≤ 2.5 s
- [ ] `02_assets.json` has `problems: []`
- [ ] Music license answered
- [ ] `[PROJECT]` and `[DECISION]` lines logged
