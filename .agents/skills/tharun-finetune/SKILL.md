---
name: tharun-finetune
description: Human-in-the-loop fine-tuning of an AI-made Tharun Speaks edit. Use whenever the user wants to move, shorten, delete, or restyle a specific clip, caption, overlay, or sound (by item ID like V1-C07), make the whole edit feel faster, slower, or punchier, lock finished parts, or review repeated manual fixes for promotion into the style config.
---

# Fine-Tuning Layer

Principle: the AI draft is the starting state; the human applies **small, traceable deltas**. Regenerating from scratch destroys the human's work — never do it.

## Two ways to tune
1. **Local (by ID):** `python .agents/skills/tharun-finetune/scripts/apply_delta.py apply --edl video-projects/<slug>/05_edl.json --video-id <slug> --delta "V1-C07 +0.2s" --reason "cut felt early"`
2. **Global (by knob):** map the user's feeling to a config key with `resources/symptom_knob_table.md`, edit `style_config.yaml`, regenerate **unlocked** items only, and report which locked items were skipped.

## Delta grammar
`<ID> +0.2s | -0.2s` shift · `<ID> len 1.4s` set duration · `<ID> start 3.2s` · `<ID> text "…"` · `<ID> source <path-or-template-id>` · `<ID> delete` · `<ID> lock | unlock`.
V1 shifts/length changes ripple so the track stays contiguous (a shift moves the cut point *into* that clip). After a delta is applied in the EDL, mirror it in ChatCut via `tharun-assembly` (steps 1–6, only the touched items).

## Rules for the agent
1. Never move, delete, or restyle an item with `locked: true`. `--source agent` refuses automatically.
2. A human delta applies, then locks the touched items.
3. Every delta is logged as `[TUNE] ID: op | before → after (reason)` and appended to `tune_history.jsonl`.
4. Deleting an item that is an SFX parent reports the orphaned SFX; resolve it (delete or re-parent) and re-run `tharun-critique`.
5. After each video, run `apply_delta.py propose --history tune_history.jsonl`. A pattern repeated in `tuning.promote_after_n_videos` videos becomes a **proposal** to change config (bump `config_version`). Wait for human approval; never change config silently.

## Review loop
Draft → human review → deltas → apply + lock + log → re-critique → human accepts. The human's approval is the reaction to your action.
