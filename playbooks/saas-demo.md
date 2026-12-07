# Playbook: SaaS / website product demo videos

Settled decisions for kinetic-typography SaaS demos (website hero video, launch promo, client work).
Source: `references/saas-demo-study.md` (Salik Ahmed hype launch = #1, Zelios UI motion = #2).
"(seed)" = taken from references, not yet proven in a run. Change it to "(proven: <run>)" once verified.

## 1. Format
| Decision | Default |
|---|---|
| Canvas | 1920×1080, 30 fps (proven: lupfut-demo-01). A 1080×1920 cut from the same parts is still to prove |
| Length | ~50 s worked well with a 35 s VO (proven: lupfut-demo-01); 15–30 s teaser (seed) |
| Language | English VO + English on-screen text (website buyers) |
| Structure | **Hybrid:** ① hype hook (dark, beat cuts, pain words, ~6 s) → ② brand reveal in brand colour → ③ feature loop (one pain → one UI moment, 6–8 s each) → ④ outcome line → ⑤ logo + URL (seed) |

## 2. Typography (kinetic)
| Decision | Default |
|---|---|
| Font | Inter only (Hirthick). Headline weight 800, supporting words 400 for mixed-weight contrast ("Rent. **Tracked.**") |
| Words per screen | 1–5. Words build one at a time on the beat |
| Colour | White on near-black for the hook; brand colour for the product name and the key word of each line |
| Motion | Rise + fade in with easeOutExpo (≈8 frames); exit with a fast blur or whip. Never linear (seed) |

## 3. UI staging
| Decision | Default |
|---|---|
| Source | Real screen recordings of the live app with **test data only** (ChatCut `record_screen`, 1920×1080 browser window) |
| Staging | Never show a raw full-screen recording. Crop the relevant panel into a floating card or a tilted 3D browser frame on a brand-tinted background, add a slow camera push, cursor click pulses, and a glow on the clicked button (seed) |
| UI moments | One per feature: the number that changes, the button that's clicked, the result pill ("Paid ✓", "Invoice sent") |

## 4. Sound
| Decision | Default |
|---|---|
| Music | High-energy CC0, 120–130 BPM, electronic/trap; cut on the beat in the hype section |
| SFX | Whoosh on every transition, UI click/pop on every on-screen interaction, impact on the brand reveal |
| VO | Gemini TTS (free API key from Hirthick, env `GEMINI_API_KEY`); confident, fast (~2.3 words/s). VO -14 LUFS mix; music 12–14 dB under VO |

## 5. Verification
Render frames at every scene boundary and on every UI interaction. Measure the mix in the `sound` view (-14 LUFS,
-1 dBFS peak). Check that no test-data screen shows anything that looks like a real person's ID or phone.

## 5b. Proven toolchain (lupfut-demo-01)
| Step | Tool |
|---|---|
| Screens | Run the product **locally** with an isolated demo DB + fake-data seed; capture with headless Playwright @2x (`content/projects/<product>/demo/`). Never log into production hosts; never show real customer data |
| VO | `pipeline/gemini_tts.py`: whole script in one request (voice Fenrir, launch style) → Whisper EN word timings → place lines by source ranges |
| Graphics | `mg-library/saas/`: KineticText (`**bold**` `[[accent]]` `__light__`), BrandReveal (wordmark image), UIStage (crop in native px, cursor/click/pill, second image), Outro (logo + URL). Register with `runs/<id>/import_media.py`; place with `assemble.py` |
| Stock look | B&W: colour correction saturation 0, exposure -0.7, contrast 1.2, vignette 0.55, grain 0.25 |
| Mix | VO ≈ -15 RMS, music -11 dB (≈ 9 dB under VO, it's a hype edit), SFX -8 to -14 dB, master Limiter ceiling -1 → -14 LUFS |

## 6. Mistakes → prevention
| Mistake | Prevention |
|---|---|
| References came as AV1 (undecodable by ChatCut ffmpeg) | yt-dlp with `-f "bv*[vcodec^=avc1]..."` |
| Script claimed features the screens didn't show ("who's paid", "book online") | Capture screens **before** the VO and check every claim against them |
| Wrong dashboard routes captured the overview twice | Read the app's router (`App.tsx` paths) before capturing |
| Stock left in colour; UI crops too wide to read; headline small | Defaults above: B&W grade, crop to the panel that proves the line, headline 96 px |
| Music intro under the hook (-37 dB) | Pick the music start so the hook already has drums; measure the A2 level for the first 5 s |
| SFX overlap rejected the whole atomic batch | Greedy track assignment by length class (impact/boom 110 f, others 40 f) |
| Peak 0.0 dBFS | Master limiter ceiling -1 on every SaaS mix |
| Fixed offsets pushed the logo block off centre | Put logo + tagline in one centred flex column; measure the block centre on a frame |
| VO claim corrected but the on-screen headline was not | After any claim change, search the script, headlines and pills for the same claim |
| Saw a silent gap in the sound view and shipped it | `silent none` is a pass condition; loop the music on a waveform-matched repeat |
| Full-frame graphic dragged by accident | Before export, check every full-frame item is at 0,0 1920×1080 |
| Timeline peak read -1.0 dBFS but the exported AAC had a +0.7 dB true peak | Limiter ceiling -3; measure the **exported file** with ebur128 peak=true (target ≤ -1) |

## 7. Approved look (Hirthick, D-031)
Dark B&W hook → brand-colour reveal → feature scenes on the **brand colour with white text** → tinted B-roll bridge (~1.2 s, one word) between scenes → **white outro with brand-colour text**, brand line and a CTA pill. LupFut: #9333FF, "Loop with the future.", "Start your pilot program", URL empty until the domain exists.

## Outro and web copy (learned in revision 3)
- Never wipe or clip a logo in. Full logo on the first frame of its scene; animate scale only.
- Payment-app lockup: logo, tagline tight under it (cancel the PNG's empty edge), CTA pill, all in one centred column whose rows unfold from height 0.
- Landing-page copy: 720p H.264 about 1.15 Mbps with faststart, a poster from the reveal, a VTT built from the voice clips' timeline frames, `preload="none"`, and a line saying the screens show sample data.
