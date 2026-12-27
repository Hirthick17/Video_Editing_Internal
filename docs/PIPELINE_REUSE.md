# Reusing the video pipelines

How another developer (or another machine) finds and runs the same editing pipelines.
Rules and decisions live in `AGENTS.md` and `playbooks/`; this file covers setup, where
things are, and what is still tied to the original machine.

## 1. What is current and what is legacy

| Current (Dec 2026) | Legacy (Nov 2026, do not extend without asking) |
|---|---|
| `AGENTS.md`, `playbooks/`, `content/`, `pipeline/`, `mg-library/`, `runs/`, `references/`, `.agents/skills/` | `app/`, `tests/`, `docs/build-pack/`, `run_web.py`, `run_studio.py`, `apply_tharun_*.py`, `reports/` |

The current pipelines are agent-driven: an AI coding agent (Claude Code, Codex, Antigravity, Cursor)
reads `AGENTS.md`, then a playbook, and edits in **ChatCut Desktop** through its MCP tools or CLI.
The README describes the legacy backend.

## 2. Two pipelines

| Pipeline | Playbook | Worked example | Output |
|---|---|---|---|
| Founder Shorts (Tanglish, 9:16) | `playbooks/shorts.md` | `runs/test-01-90-days-mistakes/` | Vertical Short with kinetic captions, B-roll, SFX |
| SaaS / website demo (English, 16:9) | `playbooks/saas-demo.md` | `runs/lupfut-demo-01/` | Product demo with AI voice-over, UI staging, motion graphics |

Each `runs/<video-id>/` folder holds the `RUN_LOG.md` (every step, decision, mistake and verified
result) plus the exact scripts and JSON used for that edit. To make a new video, copy the closest
run folder, change the IDs and paths, and follow its RUN_LOG.

## 3. Prerequisites

| Need | Used by | Notes |
|---|---|---|
| Windows + ChatCut Desktop | everything | The edit must stay visible on the ChatCut timeline |
| Node.js (`npx`) | `pipeline/cc.sh`, `pipeline/cc.py` | Calls `@chatcut/cli` when the native MCP link is down |
| Python 3.11+ with `numpy` | `pipeline/*.py` | Most scripts use only the standard library |
| `faster-whisper` + a GPU (optional) | `pipeline/transcribe_local.py` | Local word-timed transcription; see the file header |
| `playwright` | `content/projects/<product>/demo/capture_screens.py` | Headless screen capture of a local demo app |
| `ffmpeg` | cut, analysis and caption scripts | Scripts point at the copy bundled with ChatCut (see section 5) |
| `GEMINI_API_KEY` (optional) | `pipeline/gemini_tts.py`, Tanglish text pass | Read from the environment or a git-ignored `.env`. Never commit it |
| Remotion (React) | `mg-library/saas/*.jsx` | Motion-graphic source, imported into ChatCut |

## 4. Folder map

| Path | What it is | Reuse it by |
|---|---|---|
| `AGENTS.md` | Agent instructions, hard rules, logging contract | Pointing your agent at it first |
| `playbooks/*.md` | Settled decisions, measured targets, mistakes → checks | Applying them as defaults |
| `content/CONTENT_MANAGER.md` | Plan → script → shot list → schedule → package | Following it per product |
| `content/calendar.csv` | One row per video with status and dates | Adding rows for your videos |
| `content/projects/<product>/` | Brief, scripts, demo-capture tools per product | Copying `lupfut/` as a template |
| `pipeline/` | Shared tools (cut, retime, transcribe, analyse, TTS, ChatCut client) | Calling them from your run scripts |
| `mg-library/saas/` | KineticText, BrandReveal, UIStage, Outro motion graphics | Importing into ChatCut and setting props |
| `.agents/skills/` | Tharun-style Shorts skills (captions, grid, critique, fine-tune) | See `.agents/README.md`; tune `style_config.yaml` |
| `references/` | Measured studies of reference creators | Comparing your cut rhythm, loudness and caption size |
| `runs/<video-id>/` | Reproducible record of each edit | Copying the closest one |

## 5. Setup and machine-specific values

Run `setup.cmd` (or `powershell -ExecutionPolicy Bypass -File setup.ps1`) once. It installs Git, Python,
Node.js, the pipeline packages, ChatCut Desktop, and connects ChatCut to Claude Code / Codex.

All machine-specific values live in `.env` (created from `.env.example`) and are read by `pipeline/config.py`:

| Value | Default | Used by |
|---|---|---|
| `MEDIA_ROOT` | `D:\HirthicksVision` if D: exists, else `./media` | footage, stock, music, voice, demo DB, model cache |
| `FFMPEG`, `FFPROBE` | ChatCut's bundled copy, then PATH | every cut, analysis and caption script |
| `HF_CACHE` | `MEDIA_ROOT\hf-cache` | `transcribe_local.py`, `vo_words.py` |
| `GEMINI_API_KEY` | empty | `gemini_tts.py` (website-demo voice-over only) |
| `LUPFUT_SERVER` (environment) | original machine | `content/projects/lupfut/demo/run_demo_server.ps1` |

Still tied to the original machine on purpose: `runs/<video-id>/` scripts are the exact record of past
edits (their ChatCut project IDs and `D:\HirthicksVision` paths). Copy a run folder and change its IDs and
paths for your own video; don't edit the old ones.

## 6. Safety rules that travel with the pipeline

- Demo screens use only fake data from a local demo server (`run_demo_server.ps1` + `seed_demo.py`).
  The seed uses invented names and `9000xxxxxx` test phones; its credentials go to a file outside the repo.
  Never record a production app or real customer data.
- Paid ChatCut generation (`submit_*`) needs a price quote and the owner's OK first.
- Music must be CC0. Never use other creators' clips.
- Verify every layer with rendered frames and the sound view before calling an edit done.

## 7. Known gaps

- `runs/*` scripts keep their original paths and project IDs (see section 5).
- The LupFut demo-capture scripts need the private LupFut server; other products need their own capture script.
- Legacy and current code sit side by side at the top level.
- One legacy test fails: `tests/test_phase5_intake.py::test_extract_media_metadata_real_assets`
  expects width 960, but `assets/sample-media/broll-spreadsheet.mp4` is 1080 wide.
