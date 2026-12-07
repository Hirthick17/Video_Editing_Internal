"""Polish pass 2: UIStage headline 96 px (new prop headlineSize) + tighter crops on the rent and mess scenes."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "pipeline"))
from cc import call  # noqa: E402

P = "a6115efd-7e96-44da-bb61-9fa2cdd12d99"
RUN = Path(__file__).resolve().parent
I = json.loads((RUN / "ids.json").read_text())
LIB = RUN.parents[1] / "mg-library" / "saas" / "UIStage.jsx"

a = call("inspect_asset", {"projectId": P, "assetId": I["mg_UIStage"], "includeCode": True})["asset"]
props = a.get("properties") or []
if not any(p["key"] == "headlineSize" for p in props):
    props.append({"key": "headlineSize", "label": "Headline size", "type": "number", "defaultValue": 96})
r = call("edit_asset", {"projectId": P, "action": "update", "assetId": I["mg_UIStage"], "expectedRevision": a["revision"],
                        "json": json.dumps({"code": LIB.read_text(encoding="utf-8"), "properties": props})})
print("code updated:", r if isinstance(r, str) else r.get("updated"))

tl = call("preview_timeline", {"projectId": P, "views": ["timeline"], "tracks": ["V2"], "limit": 60})
items = {int(s): i for s, i in re.findall(r"\[(\d+),\d+\) motion-graphic (\w{10})", tl if isinstance(tl, str) else json.dumps(tl))}
ups = [
    {"id": items[450], "propertyOverrides": {"cropX": 500, "cropY": 0, "cropW": 2400, "cropH": 1100,
                                             "cursorX1": 0.525, "cursorY1": 0.25, "pillX": 0.5, "pillY": 0.42}},
    {"id": items[630], "propertyOverrides": {"cropX": 500, "cropY": 180, "cropW": 2600, "cropH": 1000,
                                             "cursorX1": 0.477, "cursorY1": 0.19, "pillX": 0.5, "pillY": 0.72}},
]
r = call("edit_item", {"projectId": P, "updates": ups})
print("crops updated:", len(r.get("updates", [])))
