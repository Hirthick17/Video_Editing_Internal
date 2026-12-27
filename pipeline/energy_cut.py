"""Language-independent pause removal from audio energy (ffmpeg silencedetect).

Why: ChatCut's clean_script trusts ChatCut ASR; on Tamil footage it removed 55 s of real
speech in test-01. Audio energy never mistakes speech for silence.

Usage:
  python pipeline/energy_cut.py plan.json out_edit.json
plan.json = {"projectId","timelineId","track":"V1","fps":30,"noise_db":-38,"min_pause":0.4,"pad":0.12,
             "deletes":[item ids], "clips":[{"wav":path,"assetId":id,"in":opt_s,"out":opt_s}]}
Writes an edit_item argument file: deletes the given items and lays the kept speech
ranges end to end on the track.
"""
import json
import re
import subprocess
import sys
import wave

sys.path.insert(0, __import__("os").path.dirname(__file__))
from config import FFMPEG as FF  # noqa: E402


def speech_ranges(wav: str, noise_db: float, min_pause: float, pad: float, t_in: float, t_out: float):
    with wave.open(wav) as w:
        dur = w.getnframes() / w.getframerate()
    t_out = min(t_out or dur, dur)
    err = subprocess.run([FF, "-hide_banner", "-i", wav, "-af", f"silencedetect=noise={noise_db}dB:d={min_pause}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    silences = list(zip(starts, ends + [dur] * (len(starts) - len(ends))))
    keep, cur = [], t_in
    for s, e in silences:
        if e <= t_in or s >= t_out:
            continue
        a, b = cur, min(s + pad, t_out)
        if b - a > 0.15:
            keep.append((a, b))
        cur = max(e - pad, t_in)
    if t_out - cur > 0.15:
        keep.append((cur, t_out))
    return keep


def main() -> int:
    plan = json.load(open(sys.argv[1], encoding="utf-8"))
    fps = plan.get("fps", 30)
    adds, frame = [], 0
    for c in plan["clips"]:
        for a, b in speech_ranges(c["wav"], plan.get("noise_db", -38), plan.get("min_pause", 0.4),
                                  plan.get("pad", 0.12), c.get("in", 0.0), c.get("out", 0.0)):
            n = int((b - a) * fps)
            if n < 4:
                continue
            adds.append({"type": "video", "assetId": c["assetId"], "trackId": plan.get("track", "V1"), "startFrame": frame,
                         "durationFrames": n, "sourceIn": round(a * 1e6), "fit": "cover"})
            frame += n
    out = {"projectId": plan["projectId"], "timelineId": plan["timelineId"], "adds": adds}
    if plan.get("deletes"):
        out["deletes"] = [{"id": i} for i in plan["deletes"]]
    json.dump(out, open(sys.argv[2], "w", encoding="utf-8"))
    print(f"{len(adds)} clips, {frame} frames = {frame / fps:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
