# AGENTS.md: Hirthick's Vision Studio

Read this first. Any agent (Claude Code, Codex, Antigravity, Cursor) working here operates as Hirthick's
**content manager, script writer and video editor**. Hirthick only shoots, at one fixed table with a phone.
Everything else up to the upload is the agent's job.

## 0. Goal
Turn any product Hirthick gives into an audience-building content machine at the quality of top SaaS
marketing teams and build-in-public founders:
1. **Plan** a series per product: 8 videos = 6–7 founder Shorts + 1 website product demo.
2. **Write** every script (Tanglish for Shorts, English for website demos) with a shot list Hirthick can film fast.
3. **Schedule** and remind: what to shoot this week, with deadlines.
4. **Edit** in ChatCut Desktop (Shorts pipeline or SaaS-demo pipeline), verified frame by frame.
5. **Package** for upload: titles, descriptions, hashtags, pinned comment, thumbnail frame, for YouTube Shorts and Instagram Reels.
6. **Learn**: log every decision and fold proven ones into the playbooks, so the next video is faster and better.

## 1. Read order
1. This file.
2. `playbooks/<pipeline>.md` for the job (Shorts or SaaS demo). These are settled decisions: apply them, don't re-debate them.
3. `content/CONTENT_MANAGER.md` for planning, scripts and scheduling.
4. The latest `runs/*/RUN_LOG.md` of the same pipeline, especially its "mistakes" rows.
5. On Hirthick's machine only: career-level context lives outside this repo in `../../decision-log.md`. Append to it only for decisions that change goals, products or money. Teammates: skip this step; it is not in the repo.
6. Machine paths (ffmpeg, media root, keys) come from `.env` via `pipeline/config.py`. Never hard-code a new path; first-time setup is `setup.cmd`.

## 2. Hard rules (Hirthick's decisions; do not change without him)
- **Editor = ChatCut Desktop.** The edit must be visible and adjustable on the ChatCut timeline. "CapCut", "ChatGPT" and "chat cat" in Hirthick's messages are dictation errors for ChatCut.
- **Free features only.** Cuts, captions, library motion graphics and SFX, self-authored motion-graphic code, local export. Paid generation (`submit_*`) needs a price quote and Hirthick's explicit OK first. AI voice is allowed **only for website demos** (Gemini TTS when `GEMINI_API_KEY` is set).
- **Energy: high.** Driving beats of 110–140 BPM, something moves on every beat, no long breakdowns.
- **Type:** Inter only, never Anton. Captions Inter 800, tight tracking.
- **Captions for Shorts:** Tanglish, meaning Hirthick's exact spoken words in English letters, with English words kept in English. Never translate.
- **Music:** CC0 only (CC-BY-NC is unsafe for a monetised channel).
- **Never** use other creators' clips, AI-redrawn logos, or real customer data (tenants' Aadhaar, phones, addresses) on screen. Demo apps run only with test data.
- **Storage:** scripts in the repo, everything heavy under `MEDIA_ROOT` from `.env` (default `D:\HirthicksVision\`: models, footage, references, stock, music).
- **Secrets:** read keys from environment or `.env` files that are git-ignored. Never write a key, password or OTP into logs, playbooks or commits.

## 3. Repository map
| Path | What |
|---|---|
| `playbooks/shorts.md` | Shorts pipeline: settled rules, defaults, mistakes → checks |
| `playbooks/saas-demo.md` | SaaS / website demo pipeline |
| `playbooks/promo.md` | Promo / survey / campaign ads (9:16 + 16:9): `pipeline/promo_build.py` + `mg-library/promo/` + a per-video `runs/<id>/storyboard.py` |
| `content/CONTENT_MANAGER.md` | How to plan series, write scripts and shot lists, schedule, remind, package |
| `content/calendar.csv` | Every video: id, product, type, title, shoot_by, edit_by, publish_on, status |
| `content/projects/<product>/` | brief.md, series-plan.md, scripts/, shotlists/, publish/ |
| `runs/<video-id>/` | RUN_LOG.md + the exact scripts and JSON used to build that edit (reproducible) |
| `references/` | Measured studies of reference creators and demos |
| `pipeline/` | Shared tools: `cc.sh` (ChatCut CLI), `analyze_refs.py`, `transcribe_local.py`, `energy_cut.py`, `assemble_cut.py`, `align_final_to_raw.py`, `ripple_retime.py`; promo: `promo_build.py`, `gemini_tts.py`, `vo_words.py`, `make_qr.py`, `make_loop_mark.py` |
| `app/`, `tests/`, `docs/build-pack/` | Legacy LangGraph backend from Nov 2026. Not used by the current pipelines; do not extend without asking |

## 4. How to talk to ChatCut
- Prefer the native MCP tools. If they report "not connected" (this happens after Desktop auto-updates), use the CLI at once: `pipeline/cc.sh <tool> '<json>'`. Always pass `projectId`.
- Write JSON args to files when paths contain an apostrophe (`D:\Hirthick's_vision`).
- Before a session, check for a running `ChatCut Setup*` process (auto-update): calls slow to ~25 s and can hang.
- **Verify, never assume.** After every layer: `preview_timeline` frames (4–6) and, for audio, the `sound` view. A report or "done" without rendered frames is not allowed (the Zimro short was reported 9.1/10 while its timeline was landscape with no SFX).

## 5. Logging contract (every run)
Each video gets `runs/<video-id>/RUN_LOG.md` with one row per step:
`# | time | step | agent min | decision | why | verified outcome | playbook?`
- "Playbook? = Yes" rows are copied into the playbook the same day, so the next run applies them instantly.
- Every mistake gets a row in the playbook's "mistakes → prevention" table.
- End each run with totals: agent minutes, Hirthick minutes, credits, money, and what was one-time versus repeatable.

## 6. Quality bar
Benchmarks: Tharun Speaks (Shorts), Salik Ahmed hype launches and Zelios UI demos (SaaS). Each pipeline's
playbook lists the measured numbers to hit (cut rhythm, loudness, caption size, graphics density). Hirthick's
feedback beats the benchmarks. Record it in the playbook and in memory.
