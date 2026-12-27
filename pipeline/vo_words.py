"""Word timings + per-line spans for a TTS voiceover, so a storyboard can place each script line on the timeline.

    <venv python> pipeline/vo_words.py <vo.wav> <vo.txt>
    -> <vo>.words.json  [[word, start, end], ...]   (faster-whisper small.en, local, free)
    -> <vo>.lines.json  [[start, end], ...]          one span per non-empty line of vo.txt

Lines are found by aligning the script words to the recognised words (difflib), so recognition slips
("Loop foot" for LupFut, "12" for twelve) do not shift the spans. Models live on D: (hf-cache).
"""
import difflib
import json
import re
import sys
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np


def load(path: Path) -> np.ndarray:
    with wave.open(str(path)) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    if ch > 1:
        x = x.reshape(-1, ch).mean(1)
    n = int(len(x) * 16000 / sr)
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)


def norm(w: str) -> str:
    return re.sub(r"[^a-z0-9]", "", w.lower())


def main() -> int:
    wav, txt = Path(sys.argv[1]), Path(sys.argv[2])
    from faster_whisper import WhisperModel
    m = WhisperModel("small.en", device="cpu", compute_type="int8", download_root=str(__import__("config").HF_CACHE))
    segs, _ = m.transcribe(load(wav), language="en", word_timestamps=True, beam_size=5)
    words = [[w.word.strip(), round(w.start, 2), round(w.end, 2)] for s in segs for w in s.words]
    lines = [l.strip() for l in txt.read_text(encoding="utf-8").splitlines() if l.strip()]
    script = [(i, norm(w)) for i, l in enumerate(lines) for w in l.split()]
    sm = difflib.SequenceMatcher(a=[s for _, s in script], b=[norm(w[0]) for w in words], autojunk=False)
    owner = [None] * len(words)                     # which script line each recognised word belongs to
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            owner[b + k] = script[a + k][0]
    matched = list(owner)
    for j in range(len(words)):                     # unmatched words join the nearer matched neighbour in time
        if matched[j] is not None:
            continue
        p = next((k for k in range(j - 1, -1, -1) if matched[k] is not None), None)
        n = next((k for k in range(j + 1, len(words)) if matched[k] is not None), None)
        if p is None or n is None:
            owner[j] = matched[p if n is None else n] if (p, n) != (None, None) else 0
        else:
            owner[j] = matched[n] if words[n][1] - words[j][2] < words[j][1] - words[p][2] else matched[p]
    for j in range(1, len(words)):                  # keep lines monotonic
        owner[j] = max(owner[j], owner[j - 1])
    spans = []
    for i in range(len(lines)):
        ws = [w for w, o in zip(words, owner) if o == i]
        spans.append([ws[0][1], ws[-1][2]] if ws else None)
    stem = wav.with_suffix("")
    Path(f"{stem}.words.json").write_text(json.dumps(words), encoding="utf-8")
    Path(f"{stem}.lines.json").write_text(json.dumps(spans), encoding="utf-8")
    for l, s in zip(lines, spans):
        print(s, l)
    print(" ".join(w[0] for w in words))
    return 0


if __name__ == "__main__":
    sys.exit(main())
