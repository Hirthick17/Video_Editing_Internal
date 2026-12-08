# RUN_LOG: pgvoice-promo-01 (LupFut "Your PG, your voice" survey promo)

Brief: Hirthick, 8 Dec 2026. 60 s, 9:16 + 16:9, student POV (top rule), one CTA (lupfut.in/pgvoice + QR `?r=video`).
Pipeline: `playbooks/promo.md`. Build: `storyboard.py` → `pipeline/promo_build.py spec_*.json`.

| # | step | decision | why | verified outcome | playbook? |
|---|---|---|---|---|---|
| 1 | References | Measured 5 refs; #1 (eIUWJ2NbCHg) = flat brand colour, two-weight headline, white-bordered photo card, chips, chat bubbles | Hirthick marked it "number one priority" | contact sheets in `D:/HirthicksVision/references/survey-promo` | Yes (PromoCard) |
| 2 | Script v1 | First-person student story: fake photos → hidden charges → deposit → Amma → survey → profile → CTA | POV is the top rule | `content/projects/lupfut/scripts/pgvoice-promo-01.md` | Yes |
| 3 | Recording | Full survey on a local server (fresh DB), CDP screencast 1170×2532 | never add a fake answer to the live survey | result "The Smart Planner" captured | Yes |
| 4 | Found bug | Live survey: tapping the middle of the 0–10 slider (default 5) does not count as an answer although the hint says "Slide or tap" | found while recording | reported to Hirthick | — |
| 5 | v1 build | Male voice (Fenrir), "12 questions · 4 minutes" | from the brief | exported, -15.3 LUFS | — |
| 6 | **v2 (Hirthick feedback)** | No time/length claims; young energetic female voice (Gemini Laomedeia); female POV stock; short CTA "Take the survey" + `lupfut.in/pgvoice` tight; small white Loop Block mark on top until the reveal | "4 minutes" makes students think it's long; end card looked unprofessional | v2 exports below | Yes |
| 7 | Not claimed | Voice says "super quick", not "done within seconds" | 12 questions can't honestly be called seconds | — | Yes |
| 8 | Captions | Outline instead of background box; dark text on light scenes | ChatCut sized the boxes narrower than the Inter text (stub under box) | frames 20/400 checked | Yes |
| 9 | Mix | Voice +1.5 dB, master Limiter −1.5 dB | v2 voice quieter (−17.3 LUFS); then peak hit 0.0 | 9:16 −14.6 LUFS / −1.4 dBTP; 16:9 −14.6 / −1.4 | Yes |
| 10 | Incident | The 9:16 project reverted twice to older builds between calls ("changed, not by your tool calls") | likely an open Desktop window saving its older copy | `promo_build.py --clean` rebuilds from the real timeline; re-exported and re-measured | Yes |
| 11 | QR | Decoded from the exported frames | — | 9:16 → `?r=video`, 16:9 → `?r=video16x9` | — |

## Deliverables (D:/HirthicksVision/exports)
- `lupfut_pgvoice_promo01_v2b_9x16.mp4`: 60 s, 1080×1920, −14.6 LUFS, −1.4 dBTP. ChatCut project `9d756866…`.
- `lupfut_pgvoice_promo01_v2_16x9.mp4`: 60 s, 1920×1080, −14.6 LUFS, −1.4 dBTP. ChatCut project `f76c9e22…`.
- `lupfut_pgvoice_promo01_9x16.mp4`: v1 (male voice, mentions 4 minutes). Superseded; keep only for comparison.
- Logo: `brand/lupfut/loop-mark/` (SVG + PNG, white/purple, plus the shadowed bug PNG).

## Credits (Pexels / Pixabay licences, CC0 music)
Stock: `D:/HirthicksVision/stock/pgvoice-promo-01/credits.json` + `credits2.json`. Music: "Outside The Box" by kontraamusic, Freesound 790954, CC0.

## Totals
Agent ≈ 6 h including building the reusable pipeline (one-time). Next promo: script + recording + storyboard ≈ 1.5–2 h. Hirthick: brief + one review. Credits: 0. Money: 0.
