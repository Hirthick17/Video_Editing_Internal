"""Revision 2b: undo the accidental drag on the one-click scene, smile timing, word below the face."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "pipeline"))
from cc import call  # noqa: E402
P = "a6115efd-7e96-44da-bb61-9fa2cdd12d99"
RUN = Path(__file__).resolve().parent
I = json.loads((RUN / "ids.json").read_text())
f = RUN.parents[1] / "mg-library" / "saas" / "KineticText.jsx"
s = f.read_text(encoding="utf-8")
if "offsetY" not in s:
    old = "transform: `scale(${1 + ex * 0.06})`, opacity: 1 - ex"
    assert s.count(old) == 1
    s = s.replace(old, "transform: `translateY(${Number(p.offsetY ?? 0)}px) scale(${1 + ex * 0.06})`, opacity: 1 - ex")
    f.write_text(s, encoding="utf-8")
a = call("inspect_asset", {"projectId": P, "assetId": I["mg_KineticText"], "includeCode": True})["asset"]
props = a["properties"]
if not any(p["key"] == "offsetY" for p in props):
    props.append({"key": "offsetY", "label": "Vertical offset px", "type": "number", "defaultValue": 0})
call("edit_asset", {"projectId": P, "action": "update", "assetId": I["mg_KineticText"], "expectedRevision": a["revision"],
                    "json": json.dumps({"code": s, "properties": props})})
tl = call("preview_timeline", {"projectId": P, "views": ["timeline"], "tracks": ["V1", "V2"], "limit": 60})
happy = re.search(r"\[1209,1245\) video (\w{10})", tl).group(1)
r = call("edit_item", {"projectId": P, "updates": [
    {"id": "a5cfcf873b", "left": 0, "top": 0},
    {"id": happy, "sourceIn": 3200000},
    {"id": "a423554dde", "propertyOverrides": {"offsetY": 330}}]})
print("updated", len(r["updates"]))
