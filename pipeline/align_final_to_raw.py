"""Find which raw-take ranges an existing edit used, by audio cross-correlation.

Use when an old edit exists for the same footage (re-edits) or to verify a cut.
Usage: python align_final_to_raw.py <final.mp4> <raw_wav_dir> <out.json>
Output: list of {final_start, final_end, take, src_start, score}.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__file__))
from config import FFMPEG as FF  # noqa: E402
SR = 8000


def load(path: str) -> np.ndarray:
    raw = subprocess.run([FF, "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32)
    return x / (np.abs(x).max() + 1e-9)


def xcorr(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Normalised cross-correlation of short window a over long signal b."""
    n = len(a) + len(b)
    f = np.fft.rfft(b, n) * np.conj(np.fft.rfft(a, n))
    c = np.fft.irfft(f, n)[: len(b) - len(a) + 1]
    win = np.convolve(b * b, np.ones(len(a)), "valid")
    return c / (np.sqrt(win * (a @ a)) + 1e-9)


def main() -> int:
    final = load(sys.argv[1])
    takes = {p.stem: load(str(p)) for p in sorted(Path(sys.argv[2]).glob("*.wav"))}
    win, hop = int(1.0 * SR), int(0.5 * SR)
    rows = []
    for s in range(0, len(final) - win, hop):
        a = final[s:s + win]
        if np.sqrt((a * a).mean()) < 0.01:  # silence / music-only gap
            continue
        best = (0.0, None, 0)
        for name, b in takes.items():
            c = xcorr(a, b)
            i = int(c.argmax())
            if c[i] > best[0]:
                best = (float(c[i]), name, i)
        rows.append({"final_start": round(s / SR, 2), "take": best[1], "src_start": round(best[2] / SR, 2), "score": round(best[0], 3)})
    # merge consecutive windows that continue the same take linearly
    segs = []
    for r in rows:
        if r["score"] < 0.35:
            continue
        if segs and segs[-1]["take"] == r["take"] and abs((r["src_start"] - segs[-1]["src_start"]) - (r["final_start"] - segs[-1]["final_start"])) < 0.15:
            segs[-1]["final_end"] = r["final_start"] + 1.0
            segs[-1]["n"] += 1
        else:
            segs.append({**r, "final_end": r["final_start"] + 1.0, "n": 1})
    json.dump(segs, open(sys.argv[3], "w"), indent=1)
    for g in segs:
        print(f"final {g['final_start']:5.1f}-{g['final_end']:5.1f}  <- {g['take']} @ {g['src_start']:5.2f}s  score {g['score']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
