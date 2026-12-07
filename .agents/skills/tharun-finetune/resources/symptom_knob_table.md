# Symptom → knob (all keys live in tharun-orchestrator/resources/style_config.yaml)

| What the human feels | Likely cause | Turn this | Direction |
| :-- | :-- | :-- | :-- |
| Too frantic | cuts too dense | `cadence.target_cut_interval_s` | 2.0 → 2.5 |
| Middle feels slow | long uninterrupted stretch | `cadence.max_gap_without_interrupt_s`; add `overlays.proof` | lower / +1 overlay |
| Cuts feel robotic | metronomic rhythm | `cadence.interval_jitter_pct` | raise |
| Cut lands mid-word | snapping too weak | `cadence.cut_snap_window_s` | raise |
| Hook doesn't grab | weak first seconds | `cadence.hook_interval_s`, `intensity.hook`, hook MG | lower / 5 / enable |
| Captions lag the voice | offset | `captions.sync_offset_ms` | −40, retest |
| Captions hard to read | contrast/size | `captions.font.size`, `captions.stroke.width_px` | raise |
| Sound feels cluttered | too many hits | `sfx.density_per_10s`, `sfx.min_spacing_s` | lower / raise |
| Sound feels late/early | sync | `sfx.lead_frames` | negative = sound leads |
| Music fights the voice | duck too shallow | `audio.music_duck_db` | −18 → −20 |
| Ending feels flat | momentum spent early | `intensity.reserve_for_cta`, riser, `overlays.montage` | true / enable |
| Same rhythm every video | fixed seed | `build_grid.py --seed` | change seed |
