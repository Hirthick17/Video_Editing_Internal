# .agents — Hirthick's Vision Studio (Tharun Speaks template)

Antigravity loads skills from `<workspace-root>/.agents/skills/<skill-folder>/SKILL.md` (it also still reads the older `.agent/skills`). Copy this whole `.agents` folder into the root of the workspace that holds your video projects, then open **Customizations** in the agent side panel to confirm all 8 skills are listed.

## Skills
| Skill | Role | Pipeline |
| :-- | :-- | :-- |
| `tharun-orchestrator` | Entry point, config, routing, gates, logging | all |
| `tharun-intake-script` | 5-beat script, asset hashing + guardrails | 1–2 |
| `tharun-captions` | word timestamps → 3-word cards, SRT, style payload | 3 |
| `tharun-editorial-grid` | cuts, overlays, SFX events, intensity, interrupt audit → draft EDL | 4 |
| `tharun-assembly` | six-step safe ChatCut build, reconciliation | 5 |
| `tharun-critique` | measured audit, scorecard, bounded auto-fix | 6 |
| `tharun-export-publish` | sign-off gate, render, upload package | 7 |
| `tharun-finetune` | ID-based deltas, locks, symptom→knob, config promotion | after any draft |

## The one file you tune
`skills/tharun-orchestrator/resources/style_config.yaml` — every number lives here; scripts and skills read it.

## Per-video workspace
```
video-projects/<slug>/
  assets/ (stock/ subfolder for stock)   01_script.md   02_assets.json
  03_words.json  captions.json  captions.srt  subtitle_payload.json
  edl.json (draft → 05_edl.json)  grid_summary.json  06_report.md  07_publish.md  tune_history.jsonl
```

## Requirements
Python 3.9+ and `pip install pyyaml`. Scripts: `hash_assets.py`, `chunk_captions.py`, `build_grid.py`, `audit_edl.py`, `apply_delta.py`.

## Try it without footage
```
python .agents/skills/tharun-captions/scripts/chunk_captions.py --words .agents/skills/tharun-captions/examples/words.example.json --out demo/
python .agents/skills/tharun-editorial-grid/scripts/build_grid.py --words .agents/skills/tharun-captions/examples/words.example.json --out demo/
python .agents/skills/tharun-critique/scripts/audit_edl.py --edl demo/edl.json --words .agents/skills/tharun-captions/examples/words.example.json --captions demo/captions.json
```
(The example transcript is synthetic. The audit will FAIL "Placeholders resolved" on the draft — correct until real captures/templates are assigned.)

## Known gaps (verify before first real run)
- ChatCut/Antigravity MCP tool parameter names were not available when this was written; `tharun-assembly` tells the agent to read the schemas instead of guessing.
- SFX IDs come from process.md v1; `screenshot_flash` is a placeholder.
- Open creator questions are in `skills/tharun-orchestrator/resources/process-v2-full.md`, Appendix B.
