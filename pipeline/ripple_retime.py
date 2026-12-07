"""Ripple-retime every non-A-roll layer after the A-roll cut changes.

ChatCut's own ripple only shifts the edited track. This maps each item's start frame through
the source time of the A-roll piece under it, so B-roll, graphics, SFX and captions stay on
the same spoken words after trims.

Usage: python ripple_retime.py old_cut_edit.json new_cut_edit.json timeline.txt captions.json out_items.json out_captions.json
  timeline.txt  = preview_timeline (views:["timeline"], limit 100) text for all tracks
  captions.json = read_captions result JSON (all cards of the caption track)
"""
import json
import re
import sys

FPS = 30


def mapper(old, new):
    o, n = old["adds"], new["adds"]
    assert len(o) == len(n), "piece count must match"

    def f(frame: int) -> int:
        for a, b in zip(o, n):
            if a["startFrame"] <= frame < a["startFrame"] + a["durationFrames"]:
                src = a["sourceIn"] / 1e6 + (frame - a["startFrame"]) / FPS
                nf = b["startFrame"] + round((src - b["sourceIn"] / 1e6) * FPS)
                return min(max(nf, b["startFrame"]), b["startFrame"] + b["durationFrames"] - 1)
        end_o = o[-1]["startFrame"] + o[-1]["durationFrames"]
        end_n = n[-1]["startFrame"] + n[-1]["durationFrames"]
        return frame + (end_n - end_o)  # after the last piece
    return f


def main():
    old, new = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
    f = mapper(old, new)
    tl = open(sys.argv[3], encoding="utf-8").read()
    track, updates = None, []
    for line in tl.splitlines():
        m = re.match(r"^(V\d+|A\d+) ", line)
        if m:
            track = m.group(1)
            continue
        m = re.match(r"\s+\[(\d+),(\d+)\) (video|audio|motion-graphic) (\w{10}) ", line)
        if m and track not in ("V1", "A1"):
            s = int(m.group(1))
            ns = f(s)
            if ns != s:
                updates.append({"id": m.group(4), "startFrame": ns})
    caps = json.load(open(sys.argv[4], encoding="utf-8"))
    edits = []
    for c in caps["cards"]:
        s, e = round(c["start"] / 1e6 * FPS), round(c["end"] / 1e6 * FPS)
        ns, ne = f(s), f(max(s, e - 1)) + 1
        if (ns, ne) != (s, e):
            edits.append({"action": "set_card_timing", "cardId": c["id"], "startFrame": ns, "durationFrames": max(4, ne - ns)})
    # move later items first so nothing collides on the way
    updates.sort(key=lambda u: -u["startFrame"])
    json.dump({"projectId": new["projectId"], "updates": updates, "includeLinked": False, "includeGrouped": False},
              open(sys.argv[5], "w"))
    json.dump({"projectId": new["projectId"], "action": "batch", "revision": caps.get("revision"), "edits": edits},
              open(sys.argv[6], "w"))
    print(len(updates), "items moved;", len(edits), "caption cards retimed")


if __name__ == "__main__":
    main()
