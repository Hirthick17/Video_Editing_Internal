"""Import all media for lupfut-demo-01 into ChatCut and register the 4 MG components. Writes ids.json."""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "pipeline"))
from cc import call  # noqa: E402

P = "a6115efd-7e96-44da-bb61-9fa2cdd12d99"
RUN = Path(__file__).resolve().parent
SCR = Path(r"D:\HirthicksVision\footage\lupfut-demo-01\screens")
STK = Path(r"D:\HirthicksVision\stock\lupfut-demo-01")
ids = json.loads((RUN / "ids.json").read_text()) if (RUN / "ids.json").exists() else {}


def push(name, args):
    if name in ids:
        return
    r = call("push_asset", {"projectId": P, **args})
    res = r.get("results") or []
    ids[name] = res[0]["assetId"] if res else (r.get("fileLinks") or [{}])[0].get("assetId")
    print(name, ids[name])
    (RUN / "ids.json").write_text(json.dumps(ids, indent=1))


for n in ["overview", "attendance", "invoices", "find_pg", "find"]:
    push(f"scr_{n}", {"filePath": str(SCR / f"{n}.png"), "folder": "Assets/Screens"})
push("scr_invoice_pdf", {"filePath": str(SCR / "invoice_one-1.png"), "folder": "Assets/Screens"})
for n in ["pen-ledger", "cash-count", "phone", "buffet", "calculator", "stressed-phone"]:
    push(f"stk_{n}", {"filePath": str(STK / f"{n}.mp4"), "folder": "Assets/Stock", "skipTranscription": True})
push("music", {"filePath": r"D:\HirthicksVision\music\over-loaded-hiphop_cc0_freesound-790942.mp3", "folder": "Assets/Music",
               "skipTranscription": True, "name": "Over Loaded (CC0, Freesound 790942)"})
push("vo", {"filePath": r"D:\HirthicksVision\voice\lupfut-demo-01\in2\vo_v2_fenrir.wav", "folder": "Assets/Voice",
            "skipTranscription": True, "name": "VO v2 Fenrir (Gemini TTS)"})
# brand logos already imported at project creation
ids.setdefault("logo_purple", "0d9797b1-f306-440d-b292-d72a95eb4a13")
ids.setdefault("logo_black", "f2f27850-a7c0-4e6e-8cc0-e52ae4e5c83b")

# Motion graphics: copy sources into the project workspace, then register
proj = call("read_project", {"projectId": P})
ws = Path(proj["projectHome"]["workspacePath"] if isinstance(proj, dict) and "projectHome" in proj else
          rf"C:\Users\hirth\AppData\Roaming\ChatCut\projects\{P}\project.chatcutproject\workspace") / "saas-mg"
ws.mkdir(parents=True, exist_ok=True)
LIB = RUN.parents[1] / "mg-library" / "saas"
MG = {
    "KineticText": [("text", "Text (**bold** [[accent]] __light__)", "text", "Rent. **Tracked.**"),
                    ("fontSize", "Font size", "number", 150), ("accentColor", "Accent", "color", "#7903F7"),
                    ("background", "Background (none/dark)", "text", "none"), ("stagger", "Word stagger s", "number", 0.09),
                    ("exitDuration", "Exit s", "number", 0.18)],
    "BrandReveal": [("wordmarkId", "Wordmark image", "image", ids["logo_purple"]), ("brandColor", "Brand colour", "color", "#7903F7"),
                    ("tagline", "Tagline", "text", "Your whole PG. One app."), ("accentFromWord", "Bold from word #", "number", 3)],
    "UIStage": [("screenId", "Screenshot", "image", ids["scr_overview"]), ("imgW", "Image width", "number", 3840),
                ("imgH", "Image height", "number", 2160), ("cropX", "Crop x", "number", 0), ("cropY", "Crop y", "number", 0),
                ("cropW", "Crop w", "number", 3840), ("cropH", "Crop h", "number", 2160),
                ("headline", "Headline", "text", "Rent, **at a glance.**"), ("pillText", "Pill text", "text", "Done"),
                ("pillX", "Pill x (0-1)", "number", 0.5), ("pillY", "Pill y (0-1)", "number", 0.2),
                ("cursorX0", "Cursor start x", "number", 0.15), ("cursorY0", "Cursor start y", "number", 0.85),
                ("cursorX1", "Cursor end x", "number", 0.6), ("cursorY1", "Cursor end y", "number", 0.4),
                ("clickAt", "Click at s", "number", 1.8), ("secondId", "Second image", "image", ""),
                ("secondAt", "Second image at s", "number", 99), ("secondW", "Second w", "number", 1240),
                ("secondH", "Second h", "number", 1754), ("accentColor", "Accent", "color", "#7903F7")],
    "Outro": [("logoId", "Logo image", "image", ids["logo_black"]), ("url", "URL", "text", "tell-os.onrender.com"),
              ("accentColor", "Accent", "color", "#7903F7")],
}
for name, props in MG.items():
    key = f"mg_{name}"
    shutil.copy2(LIB / f"{name}.jsx", ws / f"{name}.jsx")
    if key in ids:
        continue
    r = call("push_asset", {"projectId": P, "filePath": str(ws / f"{name}.jsx"), "type": "motion-graphic",
                            "motionGraphicAuthoring": "new", "width": 1920, "height": 1080, "duration": 4000000,
                            "name": f"SaaS · {name}", "folder": "Assets/MG",
                            "properties": [{"key": k, "label": l, "type": t, "defaultValue": v} for k, l, t, v in props]})
    res = r.get("results") or []
    ids[key] = res[0]["assetId"] if res else r
    print(key, ids[key] if isinstance(ids[key], str) else json.dumps(r)[:800])
    (RUN / "ids.json").write_text(json.dumps(ids, indent=1))
print("done", len(ids))
