#!/usr/bin/env python3
"""Fine-tuning helper: apply ID-based deltas to edl.json, lock touched items, log [TUNE], record history.

Commands
  apply   --edl edl.json --video-id my-short --delta "V1-C07 +0.2s" [--delta ...] [--reason "..."] [--source human|agent]
  propose --history tune_history.jsonl        (suggest config promotions after N videos)

Delta grammar (one string per delta):
  <ID> +0.2s | -0.2s     shift. V1 cut: moves the cut point INTO this clip (previous clip end + this start move together,
                         total length unchanged). Any other item: start and end both move.
  <ID> len 1.4s          set duration. V1 cut: end moves and the next clip's start ripples. Other items: end moves.
  <ID> start 3.2s        move start to an absolute time (non-V1 items; keeps length)
  <ID> text "Still manual?" | source path/or/template-id
  <ID> delete            V1 cut: merged into previous clip. Other items: removed (child SFX are reported as orphaned).
  <ID> lock | unlock
Rules: source=agent can never modify a locked item. source=human can, and the touched item is locked afterwards.
Requires: pip install pyyaml
"""
import argparse, json, shlex, statistics, sys
from datetime import datetime
from pathlib import Path
import yaml

DEFAULT_CFG = Path(__file__).resolve().parents[2] / "tharun-orchestrator" / "resources" / "style_config.yaml"


def secs(tok):
    return float(tok.rstrip("sS"))


def find(edl, i):
    for x in edl:
        if x["id"] == i:
            return x
    sys.exit(f"ERROR: no item with id {i}")


def v1_neighbors(edl, item):
    v1 = sorted([x for x in edl if x["track"] == "V1" and x["kind"] == "cut"], key=lambda x: x["start_f"])
    k = v1.index(item)
    return (v1[k - 1] if k > 0 else None), (v1[k + 1] if k + 1 < len(v1) else None)


def apply_one(edl, delta, fps, source):
    parts = shlex.split(delta)
    item_id, op, args = parts[0], None, parts[1:]
    it = find(edl, item_id)
    if it.get("locked") and source == "agent" and args[0] not in ("unlock",):
        return None, f"SKIPPED {item_id}: locked (agent may not modify locked items)", None
    before = {k: it.get(k) for k in ("start_f", "end_f", "text", "source")}
    touched, warn = [it], []
    a0 = args[0]
    if a0[0] in "+-" and a0[-1] in "sS":
        op, d = "shift", round(secs(a0) * fps)
        if it["track"] == "V1" and it["kind"] == "cut":
            prev, _ = v1_neighbors(edl, it)
            if prev is None:
                sys.exit("ERROR: cannot shift the first V1 cut")
            if prev.get("locked") and source == "agent":
                return None, f"SKIPPED {item_id}: previous clip {prev['id']} is locked", None
            prev["end_f"] += d; it["start_f"] += d; touched.append(prev)
            if prev["end_f"] <= prev["start_f"] or it["end_f"] <= it["start_f"]:
                sys.exit("ERROR: shift would make a clip zero/negative length")
        else:
            it["start_f"] += d; it["end_f"] += d
    elif a0 == "len":
        op, newlen = "len", round(secs(args[1]) * fps)
        old_end = it["end_f"]; it["end_f"] = it["start_f"] + newlen
        if it["track"] == "V1" and it["kind"] == "cut":
            _, nxt = v1_neighbors(edl, it)
            if nxt is not None:
                if nxt.get("locked") and source == "agent":
                    it["end_f"] = old_end
                    return None, f"SKIPPED {item_id}: next clip {nxt['id']} is locked", None
                nxt["start_f"] = it["end_f"]; touched.append(nxt)
                if nxt["end_f"] <= nxt["start_f"]:
                    sys.exit("ERROR: length change would consume the next clip")
    elif a0 == "start":
        op, new = "start", round(secs(args[1]) * fps)
        ln = it["end_f"] - it["start_f"]; it["start_f"] = new; it["end_f"] = new + ln
    elif a0 in ("text", "source"):
        op = a0; it[a0] = args[1]
    elif a0 == "delete":
        op = "delete"
        if it["track"] == "V1" and it["kind"] == "cut":
            prev, _ = v1_neighbors(edl, it)
            if prev is None:
                sys.exit("ERROR: cannot delete the first V1 cut")
            prev["end_f"] = it["end_f"]; touched = [prev]
        kids = [x["id"] for x in edl if x.get("parent_id") == item_id]
        if kids:
            warn.append(f"child SFX now orphaned: {kids}")
        edl.remove(it)
    elif a0 in ("lock", "unlock"):
        op = a0; it["locked"] = (a0 == "lock"); touched = []
    else:
        sys.exit(f"ERROR: unrecognised delta: {delta}")
    for t in touched:
        t["locked"] = True
    after = {k: (it.get(k) if op != "delete" else "DELETED") for k in before}
    msg = f"{item_id}: {op} {' '.join(args)} | before {before} -> after {after}" + (f" | WARN {'; '.join(warn)}" if warn else "")
    return {"op": op, "track": it["track"], "kind": it["kind"], "args": args}, msg, warn


def cmd_apply(a):
    cfg = yaml.safe_load(open(a.config, encoding="utf-8")); fps = cfg["canvas"]["fps"]
    edl = json.load(open(a.edl, encoding="utf-8"))
    log_path = Path(a.log) if a.log else (Path(cfg["meta"]["log_path"]) if Path(cfg["meta"]["log_path"]).parent.exists() else Path("video-automation-log.md"))
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    hist = []
    with open(log_path, "a", encoding="utf-8") as lg:
        for d in a.delta:
            rec, msg, _ = apply_one(edl, d, fps, a.source)
            print(msg)
            lg.write(f"- {now} `[TUNE]` {msg}" + (f" (reason: {a.reason})" if a.reason else "") + "\n")
            if rec:
                hist.append({"video_id": a.video_id, "ts": now, **rec})
    json.dump(edl, open(a.edl, "w", encoding="utf-8"), indent=2)
    with open(a.history, "a", encoding="utf-8") as h:
        for r in hist:
            h.write(json.dumps(r) + "\n")
    print(f"saved {a.edl}; log -> {log_path}")


def cmd_propose(a):
    cfg = yaml.safe_load(open(a.config, encoding="utf-8")); n = cfg["tuning"]["promote_after_n_videos"]
    groups = {}
    for line in open(a.history, encoding="utf-8"):
        r = json.loads(line)
        sign = "+" if r["args"][0].startswith("+") else "-" if r["args"][0].startswith("-") else ""
        groups.setdefault((r["op"], r["track"], r["kind"], sign), []).append(r)
    found = False
    for (op, track, kind, sign), rs in groups.items():
        vids = {r["video_id"] for r in rs}
        if op in ("lock", "unlock") or len(vids) < n:
            continue
        found = True
        print(f"PROPOSE: '{op}{sign}' on {track}/{kind} repeated in {len(vids)} videos ({len(rs)} times). "
              f"Review the symptom->knob table and consider a config change (bump config_version); needs human approval.")
    if not found:
        print(f"No delta pattern repeated across >= {n} videos yet.")


def main():
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    p1 = sp.add_parser("apply"); p1.add_argument("--edl", required=True); p1.add_argument("--video-id", required=True)
    p1.add_argument("--delta", action="append", required=True); p1.add_argument("--reason")
    p1.add_argument("--source", choices=["human", "agent"], default="human"); p1.add_argument("--log")
    p1.add_argument("--history", default="tune_history.jsonl"); p1.add_argument("--config", default=str(DEFAULT_CFG))
    p2 = sp.add_parser("propose"); p2.add_argument("--history", default="tune_history.jsonl"); p2.add_argument("--config", default=str(DEFAULT_CFG))
    a = ap.parse_args()
    cmd_apply(a) if a.cmd == "apply" else cmd_propose(a)


if __name__ == "__main__":
    main()
