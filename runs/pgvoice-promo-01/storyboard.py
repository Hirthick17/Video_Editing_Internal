"""Storyboard for LupFut "Your PG, your voice" survey promo (female student POV, v2), 60 s.

v2 (Hirthick, 8 Dec 2026): no time/length claims anywhere (no "4 minutes", no "12 questions"); young energetic
female voice (Gemini Laomedeia); female POV stock; short CTA + URL; small white Loop Block mark on top until the reveal.

    <venv python> runs/pgvoice-promo-01/storyboard.py          -> writes spec_9x16.json and spec_16x9.json
    <venv python> pipeline/promo_build.py runs/pgvoice-promo-01/spec_9x16.json [--rebuild]

Everything that changes between promos lives here (scenes, voice lines, captions); the builder is generic.
Times in seconds. Voice line i (source span LINES[i]) is placed at PLACE[i] on the timeline.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = "D:/HirthicksVision"
STK = f"{D}/stock/pgvoice-promo-01"
VO = f"{D}/voice/pgvoice-promo-02"
VOICE = "Laomedeia"
LOGO = f"{D}/brand/lupfut/loop-mark"
LOGO_PX = 36          # mark width on a 1080-wide canvas (~13 px on a 390-pt phone screen)
REC = f"{D}/captures/pgvoice/pgvoice_1170x2532.mp4"

LINES = json.loads(Path(f"{VO}/vo_{VOICE}.lines.json").read_text())
PLACE = [0.15, 4.5, 11.8, 16.9, 21.9, 29.6, 36.0, 47.0]
END = 60.0
END_CARD = 44.5
SCRIPT = [l.strip() for l in Path(f"{VO}/vo.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
FIX = {"Lovefoot": "LupFut's", "Loop": "LupFut's", "foot": None}   # only used when a line's word count differs from the script
MUSIC_RATE, MUSIC_DROP_SRC, TURN = 1.1, 13.7, 16.3          # CC0 beat ~92 BPM -> ~101 BPM; its drop lands on the turn
MUSIC_START = round(TURN - MUSIC_DROP_SRC / MUSIC_RATE, 2)


def phone_rect(wide):
    # Smaller phone in 9:16 so captions fit under it (recording is 1170x2532)
    return {"x": 1236, "y": 70, "w": 434, "h": 940} if wide else {"x": 260, "y": 330, "w": 560, "h": 1212}


def captions(wide):
    words = json.loads(Path(f"{VO}/vo_{VOICE}.words.json").read_text())
    out = []
    for i, (a, b) in enumerate(LINES):
        ws = [(FIX.get(w, w), s, e) for w, s, e in words if a - 0.05 <= s < b]
        ws = [(w, s, e) for w, s, e in ws if w]
        toks = SCRIPT[i].split()
        if len(toks) == len(ws):                                   # same count: show the script's exact words
            ws = [(t, s, e) for t, (_, s, e) in zip(toks, ws)]
        # phrases come from the script's punctuation; whisper only gives the timing (same word count per line)
        phrases = [ph.split() for ph in re.split(r"[.,?]\s*", SCRIPT[i]) if ph.strip()]
        if sum(map(len, phrases)) != len(ws):
            phrases = [[None] * min(3, len(ws) - k) for k in range(0, len(ws), 3)]
        k = 0
        for ph in phrases:
            n = len(ph)
            q = -(-n // 4)                                           # max 4 words on screen, evenly split
            parts = [n // q + (1 if r < n % q else 0) for r in range(q)]
            for m in parts:
                chunk = ws[k:k + m]
                k += m
                nxt = ws[k][1] if k < len(ws) else chunk[-1][2] + 0.25
                t0 = PLACE[i] + chunk[0][1] - a
                t1 = PLACE[i] + min(nxt, chunk[-1][2] + 0.6) - a
                text = " ".join(x[0] for x in chunk).rstrip(".,")
                out.append((round(t0, 2), round(t1 - t0, 2), text))
    W = 1920 if wide else 1080
    items = []
    for t0, dur, text in out:
        top = (950 if t0 < END_CARD else 50) if wide else (1590 if t0 < END_CARD else 1720)
        items.append({"track": "V6", "kind": "text", "text": text, "start": t0, "dur": dur,
                      "rect": [80, top, W - 160, 110] if not wide else [560, top, 800, 100],
                      "style": {"fontFamily": "Inter", "fontSize": 70 if not wide else 58, "fontStyle": {"variant": "normal", "weight": 800},
                                "color": "#FFFFFF", "align": "center", "letterSpacing": -1,
                                # outline, not a background box: ChatCut sizes text boxes with a fallback font, so
                                # boxes came out narrower than the Inter text with a stub under it (run log, 8 Dec)
                                "strokeColor": "#1A0638", "strokeWidth": 6}})
        if any(x <= t0 < y for x, y in SOFT):                   # light scenes: dark text, no outline
            items[-1]["style"].update({"color": "#1A0638", "strokeWidth": 0})
    return items


SOFT = [(11.6, 13.9), (29.4, 32.4)]   # light-background scenes get the purple mark, the rest the white one


def logo_bug(wide):
    """Small Loop Block mark, top centre, from 0 until the end card reveals the full logo."""
    W = 1920 if wide else 1080
    k = LOGO_PX * (W / 1080 if not wide else 1)
    cuts = [0.0] + [t for a, b in SOFT for t in (a, b)] + [END_CARD]
    out = []
    for n in range(len(cuts) - 1):
        a, b = cuts[n], cuts[n + 1]
        soft = n % 2 == 1
        size = k if soft else k * 176 / 128                       # the white PNG carries a shadow margin
        out.append({"track": "V9", "kind": "image", "asset": "logo_p" if soft else "logo_w", "start": a, "dur": round(b - a, 2),
                    "rect": [round((W - size) / 2), round(64 - (size - k) / 2), round(size), round(size)], "fit": "contain"})
    return out


def spec(wide):
    r = phone_rect(wide)
    rect = [r["x"], r["y"], r["w"], r["h"]]
    full = None  # full canvas
    ph = {"screenX": r["x"], "screenY": r["y"], "screenW": r["w"], "screenH": r["h"]}
    it = []
    V = lambda asset, start, dur, src, **k: it.append({"track": "V1", "kind": "video", "asset": asset, "start": start, "dur": dur, "in": src, "fit": "cover", **k})
    M = lambda mg, start, dur, track="V2", **props: it.append({"track": track, "kind": "mg", "mg": mg, "start": start, "dur": dur, "props": props})

    # 1. Hook (0-4.3): POV scrolling listings -> the bright listing photo tears into the real room
    V("call3", 0.0, 1.6, 1.0)
    M("ListingGlitch", 1.6, 2.1, brightId="@st_bright", realId="@st_room3", glitchAt=1.15, caption="")
    V("room3", 3.7, 0.6, 4.0)
    # 2. Problems (4.3-11.6): cuts every ~1.5-2 s
    V("bill0", 4.3, 2.0, 2.0)
    M("PromoCard", 6.3, 2.1, headline="My deposit? **Still waiting.**", photoId="@st_bill", background="brand", headlineSize=88)
    V("call1", 8.4, 1.7, 3.0)
    M("PromoCard", 10.1, 1.5, headline="**No reply.**", bubbles="me:Sir, my deposit?|me:Hello sir?|me:Please reply", bubblesAt=0.15, stepGap=0.28, background="brand")
    # 3. Parents (11.6-16.3)
    M("PromoCard", 11.6, 2.3, headline="**Amma**", bubbles="them:Is it safe ma?|them:Food okay?|me:Yes ma, all good", bubblesAt=0.25, stepGap=0.4, background="soft")
    V("wroom3", 13.9, 2.4, 5.9)
    # 4. Turn (16.3-21.4): purple wipe, the four bars lock, headline
    M("LoopMark", 16.3, 5.1, mode="wipe", headline="What if PG owners **actually listened?**")
    # 5. Survey (21.4-29.4): real screen recording inside the phone, 3-4 s shots
    M("PhoneFrame", 21.4, 8.0, layer="back", headline="Just tap · Private · Your PG profile", **ph)
    for start, dur, src in [(21.4, 3.2, 3.2), (24.6, 3.6, 6.6), (28.2, 1.2, 28.0)]:
        it.append({"track": "V3", "kind": "video", "asset": "rec", "start": start, "dur": dur, "in": src, "fit": "cover", "rect": rect, "radius": 58})
    M("PhoneFrame", 21.4, 8.0, track="V4", layer="front", **ph)
    # 6. Result (29.4-35.6): my PG profile, then I send it to my gang
    M("PromoCard", 29.4, 3.0, headline="My PG profile", photoId="@st_persona", photoFit="contain", background="soft", headlineSize=88)
    M("PromoCard", 32.4, 3.2, headline="Sent to **my gang**", bubbles="me:I'm The Smart Planner|them:Obviously!|them:Wait, doing mine", bubblesAt=0.2, stepGap=0.35, background="brand")
    # 7. Why it matters (35.6-44.5)
    V("friends3", 35.6, 3.0, 2.5)
    M("PromoCard", 38.6, 3.3, headline="What **really** matters", chips="Honest prices|Real rooms|Fair rules", chipsAt=0.4, stepGap=0.55, background="brand")
    V("calmroom0", 41.9, 2.6, 1.0, rate=0.8)
    # 8. End card (44.5-60): bars click into the loop, wordmark, CTA + QR held > 10 s
    M("LoopMark", END_CARD, END - END_CARD, mode="end", wordmarkId="@wordmark", qrId="@qr", cta="Take the survey",
      url="lupfut.in/pgvoice", small="Private · No name, no phone number · Get your PG profile")

    if wide:  # 16:9: vertical stock sits as a rounded card on the left over a purple field (PromoCard none-bg is not needed)
        for x in it:
            if x["kind"] == "video" and x["track"] == "V1":
                x["rect"] = [180, 90, 506, 900]
                x["radius"] = 48
        for x in it:
            if x["track"].startswith("V"):
                x["track"] = f"V{int(x['track'][1:]) + 1}"
        it.insert(0, {"track": "V1", "kind": "mg", "mg": "PromoCard", "start": 0, "dur": END_CARD, "props": {"headline": "", "background": "brand"}})

    # Audio: voice lines, music, SFX
    for i, ((a, b), at) in enumerate(zip(LINES, PLACE)):
        it.append({"track": "A1", "kind": "audio", "asset": "vo2", "start": at, "dur": round(b - a + 0.12, 2), "in": a, "gain": 1.5})
    mdur = round(min(60.04 / MUSIC_RATE, END - MUSIC_START), 2)
    it.append({"track": "A2", "kind": "audio", "asset": "music", "start": MUSIC_START, "dur": mdur, "in": 0, "rate": MUSIC_RATE,
               "gain": -17, "fadeIn": 0.8, "fadeOut": 2.0})
    sfx = [(1.6, "micro-whip-pan", -14), (2.72, "definitive-punch-impact", -12), (4.3, "airy-short-whoosh", -14),
           (6.3, "snappy-ui-pop-in", -12), (8.4, "airy-short-whoosh", -14), (10.25, "snappy-ui-pop-in", -13),
           (11.6, "breezy-whip-whoosh", -14), (16.3, "deep-short-whoosh", -10), (21.4, "airy-short-whoosh", -13),
           (29.4, "bright-sparkle-whoosh", -12), (32.6, "snappy-ui-pop-in", -12), (35.6, "breezy-whip-whoosh", -14),
           (38.9, "snappy-ui-pop-in", -12), (44.5, "deep-short-whoosh", -11), (END_CARD + 1.4, "snappy-ui-pop-in", -8)]
    it += [{"track": f"A{3 + n % 3}", "kind": "sfx", "sound": s, "start": t, "gain": g} for n, (t, s, g) in enumerate(sfx)]
    it += captions(wide)
    it += logo_bug(wide)

    tag = "16x9" if wide else "9x16"
    assets = {
        "vo2": {"file": f"{VO}/vo_{VOICE}.wav", "folder": "Assets/Voice"},
        "logo_w": {"file": f"{LOGO}/loop_mark_white_shadow_176.png", "folder": "Assets/Brand"},
        "logo_p": {"file": f"{LOGO}/loop_mark_purple_128.png", "folder": "Assets/Brand"},
        "st_room3": {"file": f"{STK}/stills/room3.jpg", "folder": "Assets/Stills"},
        "music": {"file": f"{D}/music/outside_the_box_cc0_freesound-790954.mp3", "folder": "Assets/Music"},
        "rec": {"file": REC, "folder": "Assets/Screen"},
        "wordmark": {"file": f"{D}/brand/lupfut/wordmark_white_alpha.png", "folder": "Assets/Brand"},
        "qr": {"file": f"{D}/brand/lupfut/qr/pgvoice_video{'16x9' if wide else ''}.png", "folder": "Assets/Brand"},
        "st_bright": {"file": f"{STK}/stills/bright4.jpg", "folder": "Assets/Stills"},
        "st_room": {"file": f"{STK}/stills/room4.jpg", "folder": "Assets/Stills"},
        "st_bill": {"file": f"{STK}/stills/bill1.jpg", "folder": "Assets/Stills"},
        "st_persona": {"file": f"{STK}/stills/persona_card.png", "folder": "Assets/Stills"},
    }
    for k in ("call3", "room3", "bill0", "call1", "wroom3", "friends3", "calmroom0"):
        assets[k] = {"file": f"{STK}/{k}.mp4", "folder": "Assets/Stock"}
    P = lambda *rows: [list(r) for r in rows]
    mg = {
        "PromoCard": {"file": "mg-library/promo/PromoCard.jsx", "props": P(
            ("headline", "Headline (**bold**)", "text", "Your PG, **your voice.**"), ("photoId", "Photo", "image", ""), ("photoFit", "Photo fit cover|contain", "text", "cover"),
            ("chips", "Chips A|B|C", "text", ""), ("bubbles", "Bubbles them:..|me:..", "text", ""), ("background", "Background brand|soft|white|none", "text", "brand"),
            ("headlineSize", "Headline size", "number", 96), ("chipsAt", "Chips at (s)", "number", 0.9), ("bubblesAt", "Bubbles at (s)", "number", 0.6),
            ("stepGap", "Step gap (s)", "number", 0.45), ("brandColor", "Brand colour", "color", "#7700F4"))},
        "PhoneFrame": {"file": "mg-library/promo/PhoneFrame.jsx", "props": P(
            ("layer", "Layer back|front", "text", "back"), ("headline", "Headline (· separated)", "text", "12 questions · 4 minutes · Private"),
            ("screenX", "Screen x", "number", r["x"]), ("screenY", "Screen y", "number", r["y"]), ("screenW", "Screen w", "number", r["w"]),
            ("screenH", "Screen h", "number", r["h"]), ("brandColor", "Brand colour", "color", "#7700F4"))},
        "ListingGlitch": {"file": "mg-library/promo/ListingGlitch.jsx", "props": P(
            ("brightId", "Listing photo", "image", ""), ("realId", "Real room photo", "image", ""), ("title", "Listing title", "text", "Spacious AC room"),
            ("subtitle", "Listing subtitle", "text", "Near college · Food included"), ("caption", "Caption", "text", ""), ("glitchAt", "Glitch at (s)", "number", 1.7))},
        "LoopMark": {"file": "mg-library/promo/LoopMark.jsx", "props": P(
            ("mode", "Mode wipe|end", "text", "end"), ("headline", "Headline (wipe)", "text", "What if PG owners **actually listened?**"),
            ("wordmarkId", "Wordmark (white)", "image", ""), ("qrId", "QR code", "image", ""), ("cta", "CTA", "text", "Take the survey"),
            ("url", "URL", "text", "lupfut.in/pgvoice"), ("small", "Small line", "text", "Private · No name, no phone number · Get your PG profile"),
            ("brandColor", "Brand colour", "color", "#7700F4"))},
    }
    return {"name": f"LupFut PG Voice Promo 01 ({'16:9' if wide else '9:16'})", "width": 1920 if wide else 1080,
            "height": 1080 if wide else 1920, "fps": 30, "designStyleId": "da73bbb9-72f2-43a8-9b9b-f9d3b3f40791", "ids": f"runs/pgvoice-promo-01/ids_{tag}.json",
            "assets": assets, "mg": mg,
            "master": [{"assetId": "builtin:audio-effect-limiter", "props": {"ceilingDb": -1.5, "attackMs": 5, "releaseMs": 80}}], "items": [x for x in it if x]}


if __name__ == "__main__":
    for wide in (False, True):
        s = spec(wide)
        out = HERE / f"spec_{'16x9' if wide else '9x16'}.json"
        out.write_text(json.dumps(s, indent=1, ensure_ascii=False), encoding="utf-8")
        print(out.name, len(s["items"]), "items; music starts", MUSIC_START)
