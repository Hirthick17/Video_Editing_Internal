# Track map (top → bottom, calibrated to the reference timeline)

| Track | Name | Holds | Governing config |
| :-- | :-- | :-- | :-- |
| `OV-M` | Proof montage | ~4 s rapid-still burst before the CTA | `overlays.montage` |
| `TXT-3` | CTA / emphasis words | large pill words, CTA pill MG | `captions.*`, `overlays.motion_graphics.cta_pill` |
| `TXT-2` | Keyword / hook text | emphasis text, MG-style text templates | `overlays.motion_graphics` |
| `TXT-1` | Main captions | 3-word kinetic cards | `captions.*` |
| `OV-P` | Proof overlays | real screenshots, chat capture, screen recording | `overlays.proof` |
| `V1` | Primary video | talking head (MCU/CU) | `cadence.*` |
| `A1` | Voice | **embedded in V1 clips** (no separate track in the reference) | `audio.voice_db` |
| `A2` | Music | one continuous bed | `audio.music_*` |
| `A3` | SFX | event-bound hits | `sfx.*` |

Open points from the reference (unconfirmed — ask the creator, do not assume): what `TXT-2` and the icon block near 17 s are; whether motion graphics belong on text tracks or a dedicated track; whether ducking was applied.
