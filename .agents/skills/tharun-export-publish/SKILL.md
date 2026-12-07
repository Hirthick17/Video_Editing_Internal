---
name: tharun-export-publish
description: Phase 7 of the Tharun Speaks pipeline. Use when the creator says the edit is ready or asks to export, render, or prepare the YouTube Shorts upload package, covering the pre-export review gate, 1080x1920 30 FPS MP4 render, three title options, SEO description with timestamps, pinned comment, and thumbnail timestamp.
---

# Export & Publishing Package (Phase 7)

## Gate 0 — human sign-off (required)
Present a review summary: `06_report.md` result, open MANUAL items, locked vs unlocked item counts, unresolved placeholders (must be none). Proceed only after the creator explicitly approves. Log the approval (`[DECISION]`).

## Render
1080×1920, `canvas.fps` fps, H.264 (`libx264`) + AAC, via ChatCut export or the FFmpeg pipeline. Record the output path, size, and SHA-256 (`[EXPORT]`).

## Publishing package → `07_publish.md` (use `resources/publish_template.md`)
- **3 title options:** high CTR, conversational, character-budget aware.
- **SEO description:** 2 short paragraphs of context, timestamps, relevant hashtags (e.g. `#shorts #tech #productivity`).
- **Pinned comment:** a conversational question that invites debate.
- **Thumbnail timestamp:** the best expression frame, usually between 0.8 s and 1.4 s — verify on the render.

Do not upload automatically; stage the package for the creator.
