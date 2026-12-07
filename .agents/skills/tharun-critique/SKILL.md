---
name: tharun-critique
description: Phase 6 of the Tharun Speaks pipeline. Use after assembly to measure the timeline against the style config (cut stats, word-snapping, interrupt gap, SFX pairing, caption coverage, compliance) with audit_edl.py, fill manual checks from ChatCut read-back, score the five style dimensions with cited evidence, and run the bounded auto-fix loop before the human gate.
---

# Dual-Engine Critique (Phase 6)

Rule: **no box is pre-ticked.** Every claim needs a measured value.

## Run the measurable engine
```
python .agents/skills/tharun-critique/scripts/audit_edl.py \
  --edl video-projects/<slug>/05_edl.json \
  --words video-projects/<slug>/03_words.json \
  --captions video-projects/<slug>/captions.json \
  --out video-projects/<slug>/06_report.md
```
Statuses: **PASS**, **FAIL**, **MANUAL** (cannot be measured from the EDL). Exit code 1 = at least one FAIL.

## Fill the MANUAL rows from ChatCut read-back
Resolution/FPS, audio levels and **ducking keyframes present**, caption bottom margin, music license answer, zero AI-diffusion imagery. Write the observed value in the report; if you cannot observe it, leave it MANUAL and say so.

## Style scorecard (pass ≥ `quality.style_pass_score`, each 0–10)
Hook quality · Cut rhythm · Caption energy · Motion-graphics relevance · Sound impact. Every score must **cite a value** from the table (e.g. "Cut rhythm 8: median 1.9 s, longest hold 3.6 s, 100% word-snapped"). A score without evidence is invalid.

## Bounded auto-fix loop
1. For each FAIL or dimension < 7, look up the cause in `resources/failure_to_fix_map.md`.
2. Fix at the *rule/config* level where possible (regenerate unlocked items); never touch locked items.
3. Re-run the audit. Repeat at most `quality.max_autofix_iterations` times.
4. Still failing → stop; hand the report to the human with the failing rows and the knob you would turn.

## Gate
- [ ] No FAIL rows, or remaining FAILs explained for the human
- [ ] MANUAL rows filled or explicitly left open
- [ ] Scorecard complete with evidence
