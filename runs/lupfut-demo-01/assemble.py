"""Assemble lupfut-demo-01 on the ChatCut timeline (51 s, 1530 frames @30).
V1 = stock (black & white) · V2 = motion graphics · A1 = VO lines · A2 = music · A3-A4 = SFX.
Scene plan and every number here is the record of decisions (see RUN_LOG.md)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "pipeline"))
from cc import call  # noqa: E402

P = "a6115efd-7e96-44da-bb61-9fa2cdd12d99"
RUN = Path(__file__).resolve().parent
I = json.loads((RUN / "ids.json").read_text())
FPS = 30
adds = []


def stock(name, s, e, src=1.0):
    adds.append({"type": "video", "media": "video", "assetId": I[f"stk_{name}"], "trackId": "V1", "startFrame": s,
                 "durationFrames": e - s, "sourceIn": int(src * 1e6), "fit": "cover"})


def mg(kind, s, e, **props):
    adds.append({"type": "motion-graphic", "assetId": I[f"mg_{kind}"], "trackId": "V2", "startFrame": s,
                 "durationFrames": e - s, "propertyOverrides": props})


def vo(src_a, src_b, at):
    adds.append({"type": "audio", "assetId": I["vo"], "trackId": "A1", "startFrame": at,
                 "durationFrames": round((src_b - src_a) * FPS), "sourceIn": int(src_a * 1e6)})


# ---- S1 hook 0-90: B&W stock cut on beats + one word each
stock("pen-ledger", 0, 30, 2); stock("cash-count", 30, 60, 3); stock("phone", 60, 90, 2)
mg("KineticText", 0, 30, text="**Rent.**", fontSize=210)
mg("KineticText", 30, 60, text="**Registers.**", fontSize=210)
mg("KineticText", 60, 90, text="**Reminders.**", fontSize=210)
# ---- S2 90-180
stock("buffet", 90, 135, 4); stock("stressed-phone", 135, 180, 3)
mg("KineticText", 90, 135, text="__Every__ **month.**", fontSize=180)
mg("KineticText", 135, 180, text="The **same mess.**", fontSize=180)
# ---- S3 180-315: questions
stock("calculator", 180, 246, 5)
mg("KineticText", 180, 213, text="Who [[paid?]]", fontSize=190)
mg("KineticText", 213, 246, text="Who **didn't?**", fontSize=190)
mg("KineticText", 246, 282, text="Dinner for [[how many?]]", fontSize=160, background="dark")
mg("KineticText", 282, 315, text="Which bed is [[free?]]", fontSize=160, background="dark")
# ---- S4 315-450 brand reveal
mg("BrandReveal", 315, 450, tagline="Your whole PG. One app.", accentFromWord=3)
# ---- S5 450-630 rent at a glance (invoices screen, stats + rows)
mg("UIStage", 450, 630, screenId=I["scr_invoices"], cropX=500, cropY=0, cropW=3300, cropH=1700,
   headline="Every tenant's rent, **at a glance.**", cursorX0=0.2, cursorY0=0.9, cursorX1=0.39, cursorY1=0.16,
   clickAt=2.2, pillText="18 tenants · Rs 1,82,000", pillX=0.42, pillY=0.34)
# ---- S6 630-825 mess headcount (attendance grid → meals to cook)
mg("UIStage", 630, 825, screenId=I["scr_attendance"], cropX=500, cropY=180, cropW=3300, cropH=1560,
   headline="Cook for the **right number.**", cursorX0=0.8, cursorY0=0.7, cursorX1=0.376, cursorY1=0.12,
   clickAt=2.4, pillText="Tonight's dinner: 13", pillX=0.5, pillY=0.84)
# ---- S7 825-1005 free beds → students ask online (public PG Finder page)
mg("UIStage", 825, 1005, screenId=I["scr_find_pg"], cropX=700, cropY=120, cropW=2600, cropH=1300,
   headline="[[3 beds]] free. **Filled online.**", cursorX0=0.1, cursorY0=0.3, cursorX1=0.72, cursorY1=0.91,
   clickAt=2.6, pillText="Enquiry sent", pillX=0.72, pillY=0.74)
# ---- S8 1005-1245 one click, one PDF
mg("UIStage", 1005, 1245, screenId=I["scr_invoices"], cropX=500, cropY=0, cropW=3300, cropH=1700,
   headline="**One click.** The whole month. [[One PDF.]]", cursorX0=0.5, cursorY0=0.6, cursorX1=0.84, cursorY1=0.045,
   clickAt=2.0, pillText="18 invoices · 1 PDF", pillX=0.33, pillY=0.5, secondId=I["scr_invoice_pdf"], secondAt=2.3)
# ---- S9 1245-1380 outcome
mg("KineticText", 1245, 1305, text="Less [[chasing.]]", fontSize=190, background="dark")
mg("KineticText", 1305, 1380, text="More **running your PG.**", fontSize=170, background="dark")
# ---- S10 1380-1530 logo + URL
mg("Outro", 1380, 1530, url="tell-os.onrender.com")

# ---- Voice (src seconds from Whisper word timings of vo_v2) → timeline frame
for a, b, at in [(0.0, 1.25, 6), (1.75, 4.1, 96), (4.45, 8.25, 186), (8.65, 12.35, 330), (12.75, 15.15, 462),
                 (15.5, 19.45, 640), (19.55, 23.1, 835), (23.45, 29.45, 1015), (29.9, 32.25, 1250), (32.7, 34.69, 1390)]:
    vo(a, b, at)

# ---- Music: Over Loaded from 6 s (tense build → full energy at the reveal)
adds.append({"type": "audio", "assetId": I["music"], "trackId": "A2", "startFrame": 0, "durationFrames": 1530,
             "sourceIn": 6_000_000, "decibelAdjustment": -14, "fadeOutDurationFrames": 45})

# ---- SFX (event-bound), round-robin A3/A4
sfx = [(0, "definitive-punch-impact", -10), (30, "micro-whip-pan", -14), (60, "micro-whip-pan", -14),
       (90, "airy-short-whoosh", -12), (180, "airy-short-whoosh", -12), (312, "deep-arrival-boom", -8),
       (450, "breezy-whip-whoosh", -12), (516, "snappy-ui-pop-in", -10), (630, "breezy-whip-whoosh", -12),
       (702, "snappy-ui-pop-in", -10), (825, "breezy-whip-whoosh", -12), (903, "snappy-ui-pop-in", -10),
       (1005, "breezy-whip-whoosh", -12), (1065, "snappy-ui-pop-in", -10), (1074, "airy-short-whoosh", -12),
       (1245, "deep-short-whoosh", -10), (1380, "bright-sparkle-whoosh", -10)]
ends = {}  # greedy: first SFX track free at this frame (impacts/booms ring ~3.5 s, whooshes/pops < 1 s)
for f, sid, db in sfx:
    length = 110 if any(w in sid for w in ("impact", "boom")) else 40
    tr = next(f"A{n}" for n in range(3, 9) if ends.get(n, -1) <= f)
    ends[int(tr[1:])] = f + length
    adds.append({"type": "audio", "assetId": f"library:sound:{sid}", "trackId": tr, "startFrame": f,
                 "decibelAdjustment": db})

res = call("edit_item", {"projectId": P, "adds": adds}, timeout=600)
made = [a.get("id") for a in res.get("adds", [])] if isinstance(res, dict) else []
print(len(made), "items placed of", len(adds))
(RUN / "placed.json").write_text(json.dumps(res, indent=1)[:200000])
