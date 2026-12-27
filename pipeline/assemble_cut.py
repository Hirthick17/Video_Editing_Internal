"""Lay an A-roll cut list on V1: snap every in/out to the quietest point nearby, then
alternate punch-in zoom on consecutive pieces of the same take (jump-cut cover).

Usage: python assemble_cut.py cut.json out_edit.json
cut.json = {"projectId","timelineId","canvas":[1080,1920],"fps":30,"punch":1.12,"snap_s":0.35,
            "deletes":[ids], "pieces":[{"assetId","wav","in","out","label"}]}
Prints the final piece list (timeline frames + snapped source times) for the run log.
"""
import json
import subprocess
import sys

import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__file__))
from config import FFMPEG as FF  # noqa: E402
SR = 16000
_cache = {}


def env(wav: str) -> np.ndarray:
    """20 ms RMS envelope."""
    if wav not in _cache:
        raw = subprocess.run([FF, "-v", "error", "-i", wav, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                             capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
        hop = SR // 50
        n = len(x) // hop
        _cache[wav] = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1))
    return _cache[wav]


def snap(wav: str, t: float, win: float) -> float:
    e = env(wav)
    a, b = max(0, int((t - win) * 50)), min(len(e) - 1, int((t + win) * 50))
    return (a + int(np.argmin(e[a:b + 1]))) / 50 if b > a else t


def main() -> int:
    c = json.load(open(sys.argv[1], encoding="utf-8"))
    fps, (W, H), punch, win = c.get("fps", 30), c.get("canvas", [1080, 1920]), c.get("punch", 1.12), c.get("snap_s", 0.35)
    adds, frame, prev_asset, zoomed = [], 0, None, False
    for p in c["pieces"]:
        a, b = snap(p["wav"], p["in"], win), snap(p["wav"], p["out"], win)
        n = int(round((b - a) * fps))
        zoomed = (not zoomed) if p["assetId"] == prev_asset else False
        item = {"type": "video", "assetId": p["assetId"], "trackId": "V1", "startFrame": frame,
                "durationFrames": n, "sourceIn": round(a * 1e6), "fit": "cover"}
        if zoomed:
            w, h = round(W * punch), round(H * punch)
            item.update({"width": w, "height": h, "left": -(w - W) // 2, "top": -(h - H) // 2})
        adds.append(item)
        print(f"{frame:5d}-{frame + n:5d}f  {p.get('label', ''):38s} src {a:6.2f}-{b:6.2f}  {'ZOOM' if zoomed else ''}")
        frame += n
        prev_asset = p["assetId"]
    out = {"projectId": c["projectId"], "timelineId": c["timelineId"], "adds": adds}
    if c.get("deletes"):
        out["deletes"] = [{"id": i} for i in c["deletes"]]
    json.dump(out, open(sys.argv[2], "w", encoding="utf-8"))
    print(f"TOTAL {frame} frames = {frame / fps:.1f}s, {len(adds)} pieces")
    return 0


if __name__ == "__main__":
    sys.exit(main())
