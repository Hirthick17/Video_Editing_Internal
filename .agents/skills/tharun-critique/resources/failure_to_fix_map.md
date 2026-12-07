# Failure → likely cause → fix

| Report row | Likely cause | Fix (prefer config / rule level) |
| :-- | :-- | :-- |
| V1 contiguity | manual edit left a gap | `tharun-finetune`: `len`/`shift` ripples V1; re-run reconcile |
| V1 clip lengths | clip > max without cover | add overlay/punch-in over it, or split; or raise `long_hold_max_s` deliberately |
| Mean cut interval vs target | jitter/snapping skew, long pauses in speech | adjust `cadence.interval_jitter_pct`, `cut_snap_window_s`, or `target_cut_interval_s`; try another `--seed` |
| Cuts snapped to word boundary | words.json stale or offset | regenerate words; check `captions.sync_offset_ms` |
| Max interrupt gap | sparse overlays/SFX | grid inserts `punch_in`; or add a proof overlay |
| SFX pairing | SFX deleted/moved without its parent | restore SFX at parent time, or remove the orphan; density drops are logged, not silent |
| SFX density | too many events | lower `sfx.density_per_10s`; raise `min_spacing_s` |
| Placeholders resolved | `TBD_*` sources left | assign real captures / templates / verified sound IDs |
| Caption coverage | partial caption pass | re-run Phase 3 on the full transcript |
| Caption chunking | manual caption edits | regenerate cards from config |
