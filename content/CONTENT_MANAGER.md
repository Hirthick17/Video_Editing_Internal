# Content manager: plan → script → shoot list → schedule → edit → package

The agent runs this loop for every product Hirthick hands over. Hirthick's only job is to shoot.

## 1. Product intake (once per product)
Create `content/projects/<product>/brief.md` from the product's code, docs and Hirthick's notes:
product name, one-line promise, who has the pain (persona), the 3–5 pains in their words, features that solve
each pain (only what is **live**), proof (screens, numbers that are true), website / CTA, and Hirthick's
honest link to the pain. Never invent customers or numbers; label targets as targets.

## 2. Series plan: 8 videos per product
`content/projects/<product>/series-plan.md`:
| # | Type | Working title | Pain / angle | Hook (first 2 s) | Proof shown | CTA |
- Videos 1–6 or 7: **founder Shorts** (9:16, 45–65 s, Tanglish, Hirthick on camera, Shorts pipeline). One pain per
  episode, told as a story: hook → pain lived → "so I built…" → app on screen → CTA.
- 1 **website demo** (16:9, 45–75 s, English, AI voice allowed, SaaS-demo pipeline).
- Order: the most universal pain first; the demo goes live before Short #1 so its CTA has a destination.
- Cadence: 3 Shorts a week (D-024). Publish Mon / Wed / Fri unless Hirthick changes it.

## 3. Scripts
`content/projects/<product>/scripts/<video-id>.md`, one per video:
- **Shorts:** Tanglish lines exactly as Hirthick should say them (English words stay English), 120–160 words for
  ~55 s. Mark the **[KEYWORD]** words that become big graphics, and the **[B-ROLL: …]** moments.
- **Website demo:** an English VO script (about 2.3 words per second) plus an on-screen kinetic text column.
- Self-check: read it aloud; the first line must work with the sound off.

## 4. Shot list for a fixed-table setup
`content/projects/<product>/shotlists/<video-id>.md`. Hirthick shoots at one table, phone on a fixed stand.
| Shot | Orientation | Framing | What to say / do | Takes | Notes |
- Orientation is always stated: 9:16 vertical for Shorts A-roll, 16:9 horizontal for screen recordings used in demos.
- Talking head: chest-up, eyes at the lens, window light on the face, the same spot every time (consistency = brand).
- Insert shots at the same table: hands on keyboard, the phone showing the app, a notebook or register (prop for the "old way").
- **One line per take.** Say the take number at the start ("take 2") so the agent can choose the best take.
- Screen recordings: the agent records them itself in ChatCut when the app is web-reachable with test data.
- Batch day: shoot 3 videos in one sitting (~45 min) using the combined list in `shotlists/batch-<week>.md`.

## 5. Footage drop-off (how the agent finds the clips)
Hirthick copies each video's files to `D:\HirthicksVision\footage\<video-id>\` (phone names are fine).
The agent then:
1. Surveys the folder (`inspect_asset sources`, no import).
2. Transcribes (Whisper for timings; Gemini for Tanglish words when the key exists).
3. Matches takes to script lines and keeps the best complete take of each line.

## 6. Calendar and reminders
`content/calendar.csv`: `video_id,product,type,title,status,shoot_by,edit_by,publish_on,notes`.
Status flow: `planned → scripted → shoot-ready → shot → editing → review → ready-to-upload → published`.
At the **start of every session**, the agent reads the calendar and tells Hirthick, in 3 lines max:
what to shoot this week (with the shot-list link), what is waiting for his review, and what is overdue.

## 7. Publishing package (stop before upload)
`content/projects/<product>/publish/<video-id>.md`:
- **YouTube Shorts:** 3 title options (≤ 60 chars, hook-first), description (2 short paragraphs + website link + 3–5 hashtags), pinned comment (a question), thumbnail frame time.
- **Instagram Reels:** caption (hook line + 2 lines + "Comment <WORD> and I'll DM you the link"), 5–8 hashtags, cover frame time.
- The exported file path and its loudness (-14 LUFS) are verified.
Hirthick uploads. The agent never uploads without an explicit request.

## 8. After publishing (learning loop)
Once a week, update `calendar.csv` with views and retention (when the YouTube API is connected), note which
hooks and pains performed, and adjust the next series plan. Log the lesson in the playbook.
