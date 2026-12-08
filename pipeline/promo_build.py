"""Build a promo edit in ChatCut from a storyboard spec (JSON). Reusable for every promo / ad / survey video.

    <venv python> pipeline/promo_build.py <spec.json> [--rebuild | --clean] [--validate]

The spec is plain data (see playbooks/promo.md and runs/pgvoice-promo-01/storyboard.py, which writes one):
{
  "name": "Project name", "width": 1080, "height": 1920, "fps": 30,
  "ids": "runs/<id>/ids_9x16.json",                         # cache of project + asset ids (rerun-safe)
  "assets": {"key": {"file": "D:/...", "folder": "Assets/Stock", "name": "optional"}},
  "mg": {"PromoCard": {"file": "mg-library/promo/PromoCard.jsx", "props": [[key, label, type, default], ...]}},
  "items": [
    {"track": "V1", "kind": "video", "asset": "room4", "start": 1.6, "dur": 2.7, "in": 0.5, "fit": "cover",
     "rect": [left, top, width, height], "radius": 58, "rate": 1.0},
    {"track": "V2", "kind": "mg", "mg": "PromoCard", "start": 0, "dur": 4, "props": {"photoId": "@worried"}},   # "@key" = asset id
    {"track": "A1", "kind": "audio", "asset": "vo", "start": 0.2, "dur": 3.9, "in": 0.0, "gain": 0, "fadeOut": 0},
    {"track": "A3", "kind": "sfx", "sound": "airy-short-whoosh", "start": 4.3, "gain": -12},
    {"track": "T1", "kind": "text", "text": "Hello", "start": 0, "dur": 1.2, "style": {...edit_item text fields}}
  ]
}
Times are seconds. Every item is placed in ONE edit_item call (atomic: all or nothing).
--rebuild deletes the items this script placed last time (ids.placed) before placing again; other items are untouched.
--clean deletes every item actually on the timeline first (use when the project was changed outside the script).
"""
import hashlib
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cc import call  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def timeline_item_ids(P: str) -> list:
    """Every item on the active timeline, read from ChatCut (not from our cache), as 10-char id prefixes."""
    import re
    out, off = [], 0
    while True:
        t = call("preview_timeline", {"projectId": P, "views": ["timeline"], "limit": 100, "offset": off})
        out += re.findall(r"\) (?:video|audio|image|gif|svg|motion-graphic|text) ([0-9a-f]{10})", t)
        m = re.search(r"more: offset=(\d+)", t)
        if not m:
            return sorted(set(out))
        off = int(m.group(1))


def main() -> int:
    spec_path = Path(sys.argv[1])
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    rebuild = "--rebuild" in sys.argv
    fps = spec.get("fps", 30)
    ids_path = ROOT / spec["ids"]
    ids = json.loads(ids_path.read_text()) if ids_path.exists() else {}
    save = lambda: ids_path.write_text(json.dumps(ids, indent=1))

    # 1. project
    if "project" not in ids:
        r = call("create_project", {"name": spec["name"], "compositionWidth": spec["width"], "compositionHeight": spec["height"]})
        ids["project"] = r.get("projectId") or r.get("project", {}).get("id")
        save()
        print("project", ids["project"])
    P = ids["project"]
    if ids.get("canvas") != [spec["width"], spec["height"]]:
        # create_project ignores compositionWidth/Height (new projects open 1080x1920); set the canvas on the timeline
        call("manage_timelines", {"projectId": P, "action": "update", "compositionWidth": spec["width"],
                                  "compositionHeight": spec["height"], "fps": spec.get("fps", 30)})
        ids["canvas"] = [spec["width"], spec["height"]]
        save()
    if spec.get("designStyleId") and not ids.get("style_applied"):
        # ChatCut only imports a new MG when the project has a Design Style (else: reference_review_required)
        call("manage_design_style", {"projectId": P, "action": "apply", "designStyleId": spec["designStyleId"]})
        ids["style_applied"] = spec["designStyleId"]
        save()

    # 2. media assets (linked in place on D:, imported once)
    for key, a in spec.get("assets", {}).items():
        if key in ids:
            continue
        args = {"projectId": P, "filePath": a["file"], "folder": a.get("folder", "Assets"), "skipTranscription": True}
        if a.get("name"):
            args["name"] = a["name"]
        r = call("push_asset", args, timeout=600)
        res = r.get("results") or []
        ids[key] = res[0]["assetId"]
        save()
        print("asset", key, ids[key])

    # 3. motion graphics: copy into the project workspace, register once, update code when the file changed
    proj = call("read_project", {"projectId": P})
    ws = Path(proj["projectHome"]["workspacePath"]) / "promo-mg"
    ws.mkdir(parents=True, exist_ok=True)
    for name, m in spec.get("mg", {}).items():
        src = ROOT / m["file"]
        shutil.copy2(src, ws / src.name)
        props = [{"key": k, "label": l, "type": t, "defaultValue": v} for k, l, t, v in m.get("props", [])]
        key = f"mg_{name}"
        code = src.read_text(encoding="utf-8")
        if not ids.get(key):
            r = call("push_asset", {"projectId": P, "filePath": str(ws / src.name), "type": "motion-graphic", "motionGraphicAuthoring": "new",
                                    "width": spec["width"], "height": spec["height"], "duration": 4_000_000, "name": f"Promo · {name}",
                                    "folder": "Assets/MG", "properties": props}, timeout=600)
            ids[key] = (r.get("results") or [{}])[0].get("assetId")
            if not ids[key]:
                raise SystemExit(f"MG {name} not created: {r.get('status')}: {r.get('nextStep', '')[:400]}")
            ids[key + "_code"] = hashlib.sha256(code.encode()).hexdigest()[:16]
            save()
            print("mg", name, ids[key])
        elif ids.get(key + "_code") != hashlib.sha256(code.encode()).hexdigest()[:16] or rebuild:
            a = call("inspect_asset", {"projectId": P, "assetId": ids[key], "includeCode": True})["asset"]
            call("edit_asset", {"projectId": P, "action": "update", "assetId": ids[key], "expectedRevision": a["revision"],
                                "json": json.dumps({"code": code, "properties": props})}, timeout=600)
            ids[key + "_code"] = hashlib.sha256(code.encode()).hexdigest()[:16]
            save()
            print("mg updated", name)

    # 4. items
    resolve = lambda v: ids[v[1:]] if isinstance(v, str) and v.startswith("@") else v
    f = lambda s: round(s * fps)
    adds = []
    for it in spec["items"]:
        k = it["kind"]
        base = {"trackId": it["track"], "startFrame": f(it["start"])}
        if k in ("video", "image"):
            a = {**base, "type": "video" if k == "video" else "image", "assetId": ids[it["asset"]], "durationFrames": f(it["start"] + it["dur"]) - f(it["start"])}
            if k == "video":
                a["media"] = "video"
                a["sourceIn"] = int(it.get("in", 0) * 1e6)
            if it.get("rect"):
                a.update(dict(zip(("left", "top", "width", "height"), it["rect"])))
            if it.get("fit"):
                a["fit"] = it["fit"]
            if it.get("radius"):
                a["borderRadius"] = it["radius"]
            if it.get("rate"):
                a["playbackRate"] = it["rate"]
            # media "video" places the picture only, so stock/recording sound never reaches the mix
            adds.append(a)
        elif k == "mg":
            adds.append({**base, "type": "motion-graphic", "assetId": ids[f"mg_{it['mg']}"], "durationFrames": f(it["start"] + it["dur"]) - f(it["start"]),
                         "propertyOverrides": {pk: resolve(pv) for pk, pv in it.get("props", {}).items()}})
        elif k == "audio":
            a = {**base, "type": "audio", "assetId": ids[it["asset"]], "durationFrames": f(it["start"] + it["dur"]) - f(it["start"]), "sourceIn": int(it.get("in", 0) * 1e6)}
            if it.get("gain") is not None:
                a["decibelAdjustment"] = it["gain"]
            if it.get("fadeIn"):
                a["fadeInDurationFrames"] = f(it["fadeIn"])
            if it.get("fadeOut"):
                a["fadeOutDurationFrames"] = f(it["fadeOut"])
            if it.get("rate"):
                a["playbackRate"] = it["rate"]
                a["audioPitchMode"] = it.get("pitch", "changePitch")
            adds.append(a)
        elif k == "sfx":
            adds.append({**base, "type": "audio", "assetId": f"library:sound:{it['sound']}", "decibelAdjustment": it.get("gain", -12)})
        elif k == "text":
            a = {**base, "type": "text", "text": it["text"], "durationFrames": f(it["start"] + it["dur"]) - f(it["start"]), **it.get("style", {})}
            if it.get("rect"):
                a.update(dict(zip(("left", "top", "width", "height"), it["rect"])))
            adds.append(a)
        else:
            raise SystemExit(f"unknown kind {k}")

    for it, a in zip(spec["items"], adds):           # optional picture/volume fades on any item
        if it["kind"] != "audio":
            if it.get("fadeIn"):
                a["fadeInDurationFrames"] = f(it["fadeIn"])
            if it.get("fadeOut"):
                a["fadeOutDurationFrames"] = f(it["fadeOut"])
    if "--clean" in sys.argv:
        # the project was changed outside this script (e.g. an open Desktop window saved an older copy):
        # delete whatever is really on the timeline, not what we placed last time
        deletes = [{"id": i} for i in timeline_item_ids(P)]
        ids.pop("master_fx", None)
    else:
        deletes = [{"id": i} for i in ids.get("placed", [])] if rebuild else []
    if "--validate" in sys.argv:
        r = call("edit_item", {"projectId": P, "adds": [a for a in adds if not str(a.get("assetId", "")).startswith("library:")], "validateOnly": True}, timeout=900)
        print(json.dumps(r)[:3000])
        return 0
    if spec.get("master") and not ids.get("master_fx"):     # master bus effects (e.g. limiter), added once
        adds += [{"type": "audio-effect", "assetId": m["assetId"], "target": "master", "propertyOverrides": m.get("props", {})}
                 for m in spec["master"]]
    r = call("edit_item", {"projectId": P, "adds": adds, "deletes": deletes}, timeout=900)
    fx = [x.get("id") for x in r.get("adds", []) if x.get("type") == "audio-effect"]
    if fx:
        ids["master_fx"] = fx
    ids["placed"] = [x.get("id") for x in r.get("adds", []) if x.get("type") != "audio-effect"]
    save()
    print(f"placed {len(ids['placed'])} of {len(adds)} items; deleted {len(deletes)}; project {P}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
