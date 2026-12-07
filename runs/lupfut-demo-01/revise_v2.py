"""Revision 2 (Hirthick, 2026-12-02): centred reveal, purple scenes + white text, B-roll between scenes,
white outro with the pilot CTA, brighter purple. Also: music loop fix and the 'Filled online' claim fix."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "pipeline"))
from cc import call  # noqa: E402

P = "a6115efd-7e96-44da-bb61-9fa2cdd12d99"
RUN = Path(__file__).resolve().parent
LIB = RUN.parents[1] / "mg-library" / "saas"
I = json.loads((RUN / "ids.json").read_text())
PURPLE = "#9333FF"


def push(name, args):
    if name not in I:
        I[name] = call("push_asset", {"projectId": P, **args})["results"][0]["assetId"]
        (RUN / "ids.json").write_text(json.dumps(I, indent=1))


# rollback point before touching the approved v1
if "v1_backup" not in I:
    b = call("duplicate_project", {"projectId": P, "name": "LupFut Website Demo 01 - v1 backup"})
    I["v1_backup"] = re.search(r"[0-9a-f]{8}-[0-9a-f-]{27}", json.dumps(b).replace(P, "")).group(0)
    (RUN / "ids.json").write_text(json.dumps(I, indent=1))
    print("v1 backup project", I["v1_backup"])

push("logo_white_alpha", {"filePath": r"D:\HirthicksVision\brand\lupfut\wordmark_white_alpha.png", "folder": "Assets/Brand"})
push("logo_purple_alpha", {"filePath": r"D:\HirthicksVision\brand\lupfut\wordmark_purple_alpha.png", "folder": "Assets/Brand"})
push("vo_outro", {"filePath": r"D:\HirthicksVision\voice\lupfut-demo-01\in3\vo_outro_fenrir.wav", "folder": "Assets/Voice", "skipTranscription": True})
for n in ("pot-steam", "team-laptop", "files-a", "happy-man"):
    push(f"stk_{n}", {"filePath": rf"D:\HirthicksVision\stock\lupfut-demo-01\{n}.mp4", "folder": "Assets/Stock", "skipTranscription": True})

# ---- component sources: KineticText gets brand/tint backgrounds, UIStage gets a brand theme
kt = (LIB / "KineticText.jsx").read_text(encoding="utf-8")
if '"tint"' not in kt:
    def sub(s, old, new):
        assert s.count(old) == 1, (s.count(old), old[:60])
        return s.replace(old, new)
    kt = sub(kt, 'const dark = p.background === "dark";',
             'const dark = p.background === "dark";\n  const brand = p.background === "brand"; // solid brand colour\n'
             '  const tint = p.background === "tint"; // translucent brand colour over B-roll')
    kt = sub(kt, 'backgroundColor: dark ? "#07040C" : "transparent"',
             'backgroundColor: dark ? "#07040C" : brand ? accent : tint ? `${accent}99` : "transparent"')
    kt = sub(kt, 'const color = wd.kind === "accent" ? accent : "#FFFFFF";',
             'const color = wd.kind === "accent" && !brand && !tint ? accent : "#FFFFFF";')
    kt = sub(kt, 'textShadow: dark ? "none"', 'textShadow: dark || brand ? "none"')
    (LIB / "KineticText.jsx").write_text(kt, encoding="utf-8")
ui = (LIB / "UIStage.jsx").read_text(encoding="utf-8")
if "p.theme" not in ui:
    def sub2(s, old, new, n=1):
        assert s.count(old) == n, (s.count(old), old[:60])
        return s.replace(old, new)
    ui = sub2(ui, '  const imgW = Number(p.imgW ?? 3840)', '  const brandBg = (p.theme ?? "brand") === "brand"; // brand = brand-colour background, white text\n  const imgW = Number(p.imgW ?? 3840)')
    ui = sub2(ui, '<AbsoluteFill style={{ backgroundColor: "#07040C", overflow: "hidden" }}>', '<AbsoluteFill style={{ backgroundColor: brandBg ? accent : "#07040C", overflow: "hidden" }}>')
    ui = sub2(ui, 'background: `radial-gradient(55% 60% at 50% 62%, ${accent}55 0%, ${accent}12 45%, transparent 75%)`',
              'background: brandBg ? "radial-gradient(60% 65% at 50% 60%, rgba(255,255,255,0.22) 0%, rgba(255,255,255,0.05) 50%, transparent 78%)" : `radial-gradient(55% 60% at 50% 62%, ${accent}55 0%, ${accent}12 45%, transparent 75%)`')
    ui = sub2(ui, 't={t} accent={accent} size=', 't={t} accent={brandBg ? "#FFFFFF" : accent} size=')
    (LIB / "UIStage.jsx").write_text(ui, encoding="utf-8")

NEW = {"KineticText": [], "UIStage": [("theme", "Theme (brand/dark)", "text", "brand")],
       "BrandReveal": [("logoWidth", "Logo width", "number", 1060), ("logoRatio", "Logo w/h", "number", 3.65)],
       "Outro": [("logoWidth", "Logo width", "number", 900), ("logoRatio", "Logo w/h", "number", 3.65), ("tagline", "Tagline", "text", "Loop with the future."),
                 ("cta", "Button text", "text", "Start your pilot program"), ("backgroundColor", "Background", "color", "#FFFFFF"),
                 ("taglineAt", "Tagline at s", "number", 1.2), ("ctaAt", "Button at s", "number", 2.7)]}
for name, extra in NEW.items():
    a = call("inspect_asset", {"projectId": P, "assetId": I[f"mg_{name}"], "includeCode": True})["asset"]
    props = a.get("properties") or []
    for p in props:
        if p["key"] in ("accentColor", "brandColor"):
            p["defaultValue"] = PURPLE
    have = {p["key"] for p in props}
    props += [{"key": k, "label": l, "type": t, "defaultValue": v} for k, l, t, v in extra if k not in have]
    call("edit_asset", {"projectId": P, "action": "update", "assetId": I[f"mg_{name}"], "expectedRevision": a["revision"],
                        "json": json.dumps({"code": (LIB / f"{name}.jsx").read_text(encoding="utf-8"), "properties": props})})
    print("component updated:", name)

# ---- timeline (IDs from the live read-back; fail loudly if Hirthick moved something)
tl = call("preview_timeline", {"projectId": P, "views": ["timeline"], "limit": 100})
tl = tl if isinstance(tl, str) else json.dumps(tl)
sec = {m.group(1): m.group(2) for m in re.finditer(r"^((?:V|A)\d+) [^\n]*\n((?:  [^\n]*\n?)*)", tl, re.M)}
V2 = {int(s): i for s, i in re.findall(r"\[(\d+),\d+\) motion-graphic (\w{10})", sec["V2"])}
A1 = {int(s): i for s, i in re.findall(r"\[(\d+),\d+\) audio (\w{10})", sec["A1"])}
A2 = {int(s): i for s, i in re.findall(r"\[(\d+),\d+\) audio (\w{10})", sec["A2"])}


def mg(at, dur=None, **props):
    u = {"id": V2[at], "propertyOverrides": props}
    if dur:
        u["durationFrames"] = dur
    return u


ups = [mg(315, wordmarkId=I["logo_white_alpha"], brandColor=PURPLE),
       mg(450, 144, theme="brand", accentColor=PURPLE), mg(630, 159, theme="brand", accentColor=PURPLE),
       mg(825, 144, theme="brand", accentColor=PURPLE, headline="**3 beds** free. **Enquiries online.**"),
       mg(1005, 204, theme="brand", accentColor=PURPLE, headline="**One click.** The whole month. **One PDF.**"),
       mg(1245, background="brand", accentColor=PURPLE), mg(1305, background="brand", accentColor=PURPLE),
       mg(1380, logoId=I["logo_purple_alpha"], accentColor=PURPLE, url="", tagline="Loop with the future.", cta="Start your pilot program",
          taglineAt=1.23, ctaAt=2.77),
       {"id": A2[0], "durationFrames": 1140, "fadeOutDurationFrames": 0}]
ups += [mg(s, accentColor=PURPLE) for s in V2 if s < 315]
adds = []
# B-roll between scenes: V1 clip + purple-tinted KineticText word on V2
for s, e, clip, src, word in [(594, 630, "pot-steam", 2, "**Mess.**"), (789, 825, "team-laptop", 2, "**Beds.**"),
                              (969, 1005, "files-a", 2, "**Invoices.**"), (1209, 1245, "happy-man", 1.8, "**Sorted.**")]:
    adds.append({"type": "video", "media": "video", "assetId": I[f"stk_{clip}"], "trackId": "V1", "startFrame": s, "durationFrames": e - s,
                 "sourceIn": int(src * 1e6), "fit": "cover"})
    adds.append({"type": "motion-graphic", "assetId": I["mg_KineticText"], "trackId": "V2", "startFrame": s, "durationFrames": e - s,
                 "propertyOverrides": {"text": word, "fontSize": 230, "background": "tint", "accentColor": PURPLE}})
    adds.append({"type": "audio", "assetId": "library:sound:airy-short-whoosh", "trackId": "A5", "startFrame": s, "decibelAdjustment": -12})
# closing voice line replaces "LupFut. Try it today."
adds.append({"type": "audio", "assetId": I["vo_outro"], "trackId": "A1", "startFrame": 1390, "durationFrames": 122, "sourceIn": 0})
# music: track's full section ends at ~48 s, so from frame 1140 (src 47.0) jump back 16 bars (23.703 s, waveform-matched)
adds.append({"type": "audio", "assetId": I["music"], "trackId": "A2", "startFrame": 1140, "durationFrames": 390, "sourceIn": 23297000,
             "decibelAdjustment": -11, "fadeOutDurationFrames": 30})
r = call("edit_item", {"projectId": P, "updates": ups, "deletes": [{"id": A1[1390]}], "adds": adds}, timeout=600)
print("updates", len(r["updates"]), "adds", len(r["adds"]), "deletes", len(r["deletes"]))
