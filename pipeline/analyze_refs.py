"""Measure reference videos: cut rhythm, loudness, rough tempo, and contact sheets.

Usage: <venv python> pipeline/analyze_refs.py <folder with *.mp4 + *.info.json> <out folder>
Outputs per video: <id>_sheet.jpg (30 frames spread over the whole video, 6x5),
<id>_hook.jpg (first 3 s at 4 fps), and summary.json with:
cuts/10 s, median/mean/min/max shot, cuts in first 5 s, integrated LUFS, onset-based BPM estimate.
"""
import json
import re
import statistics
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__file__))
from config import FFMPEG as FF  # noqa: E402


def bpm_estimate(path: Path) -> float | None:
    """Onset-envelope autocorrelation tempo (60-180 BPM). Rough, good enough to tell lo-fi from hype."""
    raw = subprocess.run([FF, "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", "11025", "-t", "90",
                          "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32)
    if len(x) < 11025 * 10:
        return None
    hop = 256
    n = len(x) // hop
    e = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1))
    on = np.maximum(0, np.diff(np.log1p(e)))
    on -= on.mean()
    ac = np.correlate(on, on, "full")[len(on) - 1:]
    fps = 11025 / hop
    lags = np.arange(len(ac)) / fps
    ok = (lags > 60 / 180) & (lags < 60 / 60)
    if not ok.any():
        return None
    lag = lags[ok][int(np.argmax(ac[ok]))]
    return round(60 / lag, 1)


def main() -> int:
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    summary = {}
    for mp4 in sorted(src.glob("*.mp4")):
        info_p = mp4.with_suffix(".info.json")
        info = json.loads(info_p.read_text(encoding="utf-8")) if info_p.exists() else {}
        dur = float(info.get("duration") or 0) or float(re.search(r"Duration: (\d+):(\d+):([\d.]+)", subprocess.run(
            [FF, "-i", str(mp4)], capture_output=True, text=True, errors="replace").stderr).group(3))
        r = subprocess.run([FF, "-hide_banner", "-i", str(mp4), "-filter:v", "scale=480:-2,select='gt(scene,0.28)',showinfo",
                            "-an", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        cuts = [float(m) for m in re.findall(r"pts_time:([\d.]+)", r.stderr)]
        b = [0.0] + cuts + [dur]
        shots = [round(y - x_, 2) for x_, y in zip(b, b[1:]) if y - x_ > 0.05]
        r2 = subprocess.run([FF, "-hide_banner", "-i", str(mp4), "-vn", "-af", "ebur128", "-f", "null", "-"],
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
        lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", r2.stderr)
        summary[mp4.stem] = {
            "title": info.get("title"), "channel": info.get("channel"), "views": info.get("view_count"),
            "duration_s": round(dur, 1), "size": f'{info.get("width")}x{info.get("height")}',
            "cuts": len(cuts), "cuts_per_10s": round(len(cuts) / dur * 10, 2) if dur else None,
            "shot_median_s": statistics.median(shots) if shots else None,
            "shot_mean_s": round(statistics.mean(shots), 2) if shots else None,
            "shot_max_s": max(shots) if shots else None, "cuts_in_first_5s": sum(1 for c in cuts if c < 5),
            "integrated_lufs": float(lufs[-1]) if lufs else None, "bpm_estimate": bpm_estimate(mp4),
        }
        step = max(dur / 30, 0.5)
        subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-i", str(mp4), "-vf",
                        f"fps=1/{step:.3f},scale=320:-2,tile=6x5", "-frames:v", "1", str(out / f"{mp4.stem}_sheet.jpg")])
        subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-t", "3", "-i", str(mp4), "-vf",
                        "fps=4,scale=320:-2,tile=6x2", "-frames:v", "1", str(out / f"{mp4.stem}_hook.jpg")])
        summary[mp4.stem]["sheet_step_s"] = round(step, 2)
    (out / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=1, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
