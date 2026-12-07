# Reference study: SaaS product demo videos (measured 2026-12-01)

Files: `D:\HirthicksVision\references\saas-demo\` (private, never published). Tool: `pipeline/analyze_refs.py`.
Download rule: force H.264 (`-f "bv*[vcodec^=avc1]..."`); ChatCut's ffmpeg cannot decode AV1.

| Ref | Priority | Views | Length | Cuts / 10 s | Median shot | BPM est. | LUFS | Style |
|---|---|---|---|---|---|---|---|---|
| f5qWATZEne0 Salik Ahmed "SaaS Launch / Hype Promo" | **#1** | 150 | 31 s | **9.4** | **0.93 s** | **129** | -7.7 | Dark hype: moody B&W stock, one phrase per shot, brand colour only at the name reveal |
| SgmuplXU2iY Zelios "LangEase launch ad" | **#2** | 455k | 33 s | 0 | one continuous move | 118 | -13.8 | Light UI motion: floating UI cards, cursor clicks, counters, word-by-word build, 3D tilted phones |
| wwIt5ZvROrs Zelios "Fintech demo" (iBanPay) | high fit | 295k | 48 s | 0.6 | 13 s (continuous) | 99 | -12.5 | **Purple** problem → solution UI walkthrough; closest to LupFut |
| NDXYdIB2YgY Resync "SaaS demo" | ref | 685 | 21 s | 0.5 | continuous | 118 | -23.5 | UI animation |
| y0DMsRT2U1U Motion Swell (vertical) | ref | 392k | 11 s | 3.6 | 1.7 s | — | -24.4 | Vertical UI animation snippet |

## The grammar (what every reference shares)
1. **Kinetic typography carries the story.** One idea per screen, 1–5 words. Words build one at a time, with mixed weight or style inside a line ("They *move*." / "Any **language** · Instantly").
2. **Problem first.** The iBanPay opener: "Still manually [typing] payment details?" Hook in under 2 s.
3. **Brand reveal = colour reveal.** The product name lands with the brand colour after a neutral or dark opening.
4. **Real UI, staged, not raw screen recordings.** The UI is cropped into floating cards or tilted 3D browser and phone frames, with a cursor clicking, buttons glowing on click, counters ticking, pills like "Payment approved", and check-mark animations. Camera pushes and parallax tie it together.
5. **Two energy modes.** Hype (ref #1): hard cuts on every beat, about 1 s shots, about 129 BPM. UI-motion (Zelios): no hard cuts, a continuous camera, about 115–120 BPM. Both are high-energy because something moves every beat.
6. **Ending.** Outcome line ("Save time", "All the power. Zero friction.") → logo build → URL pill.
7. **Sound.** Driving electronic beat, whooshes on every transition, UI clicks and pops on interactions.

## Blueprint for LupFut (and every future SaaS demo)
Hybrid: open in **hype mode** (dark, beat cuts, pain words), switch to **UI-motion mode** at the brand reveal (purple), then the feature loop and an outcome + logo + URL ending. 16:9, 45–75 s, 120–130 BPM.
