"""Revision 3 (Hirthick, 2026-12-02): outro at 46 s. Full logo from its first frame, centred, tight logo/tagline spacing."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "pipeline"))
from cc import call  # noqa: E402

P = "a6115efd-7e96-44da-bb61-9fa2cdd12d99"
RUN = Path(__file__).resolve().parent
I = json.loads((RUN / "ids.json").read_text())
a = call("inspect_asset", {"projectId": P, "assetId": I["mg_Outro"], "includeCode": True})["asset"]
props = a["properties"]
have = {p["key"] for p in props}
for k, l, v in (("logoPad", "Empty share under logo ink", 0.05), ("gap", "Logo to tagline gap px", 0), ("taglineSize", "Tagline size px", 92)):
    if k not in have:
        props.append({"key": k, "label": l, "type": "number", "defaultValue": v})
call("edit_asset", {"projectId": P, "action": "update", "assetId": I["mg_Outro"], "expectedRevision": a["revision"],
                    "json": json.dumps({"code": (RUN.parents[1] / "mg-library/saas/Outro.jsx").read_text(encoding="utf-8"), "properties": props})})
r = call("edit_item", {"projectId": P, "updates": [{"id": sys.argv[1], "propertyOverrides": {"logoWidth": 1100}}]})
print("ok", len(r["updates"]))
