# Run log: lupfut-demo-01 (LupFut website product demo, SaaS-demo pipeline)

ChatCut project: `LupFut Website Demo 01 (SaaS kinetic)` · id `a6115efd-7e96-44da-bb61-9fa2cdd12d99` · 1920×1080
Design Style: "LupFut" (da73bbb9): #7903F7 / black / white, Inter 800/400, motion rules.
Brand assets: 2 wordmarks in Assets/Brand (white on purple; white+purple on black).

| # | Step | Agent min | Decision | Why | Verified outcome | Playbook? |
|---|---|---|---|---|---|---|
| 1 | Reference study | 15 | 5 refs downloaded (forced H.264), measured with `pipeline/analyze_refs.py` (cuts, LUFS, BPM, 30-frame sheets) | Hirthick's priority: f5qWATZEne0 #1, SgmuplXU2iY #2 | Hype mode 9.4 cuts/10 s, 129 BPM; UI-motion mode continuous; purple fintech ref = LupFut template → `references/saas-demo-study.md` | Yes (playbook seed) |
| 2 | AV1 failure | 3 | Re-download as H.264 | ChatCut ffmpeg cannot decode AV1 | All 5 decodable | Yes |
| 3 | Brand | 3 | Purple measured from logo pixels: #7903F7 | Never eyeball brand colours | Design Style saved + applied | Yes |
| 4 | Brief | 5 | Built from code + decision log only; unknowns marked "to confirm" | No invented claims | `content/projects/lupfut/brief.md` | Yes (content manager §1) |
| 5 | Gemini key + TTS | 4 | `pipeline/gemini_tts.py` (gemini-2.5-flash-preview-tts, voice Fenrir, "high-energy launch VO" style prompt); whole script in **one request**, then split by Whisper word timings | Saves free-tier quota; Whisper EN gives exact line boundaries | VO v2 34.7 s; every line verified by transcript | Yes §4 |
| 6 | Claims vs app | 3 | Changed 2 lines after seeing the real screens: "Every tenant's rent, at a glance" (invoices show Issued, not Paid) and "students can ask for one online" (enquiry, not booking) | Never claim a feature the screen doesn't show | Script + VO regenerated | Yes (rule: verify claims on captured screens before the VO) |
| 7 | Screen capture | 25 (once) | Chrome extension offline, and the live host is not a test host → ran LupFut **locally** with an isolated demo DB on D: (`content/projects/lupfut/demo/run_demo_server.ps1`), seeded fake data (`seed_demo.py`, idempotent), captured with headless Playwright @2x (`capture_screens.py`), invoices via API → `pdftoppm` | Credential rules + no real tenant data | 8 screens + invoice PDF; sidebar still says "TellOS PG", so crops exclude it | Yes §3 |
| 8 | Music + stock | 6 | CC0 "Over Loaded" (Freesound 790942, ~161 BPM, 60 s) from 9 s; 6 Pixabay clips graded B&W (sat 0, exp -0.7, contrast 1.2, vignette, grain) | High energy; ref #1 look | Hook has music from 2 s; track ends exactly at 51 s | Yes §4 |
| 9 | Motion graphics | 30 | 4 self-authored Remotion components in `mg-library/saas/`: KineticText, BrandReveal, UIStage, Outro (free; editable props) | Reusable for every future SaaS demo | Registered + placed; frames verified | Yes §2–3 |
| 10 | Assembly | 6 | `runs/lupfut-demo-01/assemble.py`: 10 scenes, 51 s; VO lines on scene starts; SFX greedy-assigned to free tracks by length class | First batch failed on SFX overlap (atomic, nothing placed) | 51 items placed | Yes §4 |
| 11 | Polish | 10 | B&W grade, tighter UI crops (rent: stats + 8 rows; mess: "Out" rows), headline 96 px (new prop) | Frames showed colour stock + UI too small to read | Verified frames f15–f1150 | Yes |
| 12 | Mix | 5 | Music sourceIn 6 → 9 s, -11 dB; master limiter ceiling -1, input -1 | Hook music was -37 dB; peak 0.0 dBFS | **-13.9 LUFS, -1.0 dBFS** | Yes §4 |
| 13 | Export | 2 | Local H.264 1080p → `D:\HirthicksVision\exports\lupfut-demo-01_v1_1080p.mp4` | Free | queued | — |

## Totals
- Agent time: ~2.5 h wall clock, of which ~1 h was one-time setup (Gemini, local demo server + seed, Playwright, the MG library) that the next SaaS demo reuses.
- Hirthick time: ~10 min (key, approvals). Credits: 0. Money: ₹0 (Gemini free tier: 2 TTS requests).
- Next SaaS demo estimate: 60–90 min (new screens + script; components, pipeline and checks are reused).

## Open for Hirthick
1. Pronunciation of "LupFut" by the AI voice (Whisper heard "LoopFut"): listen and tell me if it needs a phonetic hint.
2. Dashboard sidebar still brands "TellOS PG". Rename in the app before future demos (crops hide it for now).
3. URL pill shows tell-os.onrender.com. Swap to lupfut.com later: one property on the Outro item.

## Revision 2 (Hirthick's review, timecodes read as SS:FF)
| # | Step | Decision | Why | Verified outcome | Playbook? |
|---|---|---|---|---|---|
| 14 | Reveal alignment | Logo + tagline are one centred flex column; transparent tight-cropped wordmark | v1 lifted the logo by a fixed offset: block sat ~90 px high | f423 block centre = frame centre | Yes |
| 15 | Colour | #9333FF; app + outcome scenes brand background, white text; white outro, purple text | Hirthick's review (D-031) | Frames checked | Yes |
| 16 | B-roll bridges | 36 frames after each VO line ends: pot, students, files, smile; purple tint + one word | No retiming of VO or scenes needed | Clips previewed before import | Yes |
| 17 | Music | At frame 1140 jump back 23.703 s (waveform-matched repeat) | Track's full section ends at 48 s of 60; v1 had a silent gap at 44 s that was seen and not fixed | `silent none`, -14.1 LUFS | Yes |
| 18 | Claim | "Filled online" → "Enquiries online" | VO had been corrected, the headline had not | f920 | Yes |
| 19 | Stray offset | One-click scene at left -44.09 / top -4.26 (likely an accidental drag in the viewer) reset to 0,0 | Black strip on the right edge | f1060, f1150 | Yes |

v1 backup: ChatCut project 2b0234cd-867e-4186-bce4-d2941eb0d1cb. Scripts: revise_v2.py, revise_v2b.py. 1 more Gemini TTS request, 0 credits.

## Revision 3 (2026-12-02 12:39 IST, Hirthick: "text of the logo at 46th second is not clear… align in the middle… less line spacing")
| # | Step | Decision | Why | Verified outcome | Playbook? |
|---|---|---|---|---|---|
| 20 | Outro lockup | Whole logo from its first frame (scale only, no wipe), 1100 px; tagline Inter 700 tight under the logo; rows unfold from 0 height so the block is centred at every frame | v2 wiped the logo in (f1384 showed "Lup") and invisible rows pushed it off centre | f1380 to f1529 rendered and checked | Yes |
| 21 | Export | `exports/lupfut-demo-01_v3_1080p.mp4` | | -14.2 LUFS, -1.0 dB true peak | |
| 22 | Web copy | 720p, NVENC 1.15 Mbps, faststart, 7.3 MB + poster + VTT captions from the VO clip positions | Landing page | Plays from the local server with Range | Yes |

Script: revise_v3.py. 0 credits.
