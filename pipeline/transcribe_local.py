"""Free local transcription with word timings (Whisper large-v3 via faster-whisper).

Why: ChatCut's cloud ASR loops and formalises casual Tamil/Tanglish speech (see
docs/reference-study-tharun.md and decision-log F-079). This produces word-timed Tamil
text that the agent converts to Tanglish captions; the creator reviews the text once.

Storage rule (D-025): run this script from C:, keep models, audio and outputs on D:.

Usage:
  D:\\HirthicksVision\\.venv\\Scripts\\python.exe pipeline/transcribe_local.py <audio_dir> <out_dir> [--model large-v3] [--lang ta]
Output: one <name>.json per audio file: {"file","duration","language","segments":[{"start","end","text","words":[{"start","end","word","p"}]}]}
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("HF_HOME", r"D:\HirthicksVision\hf-cache")


def add_cuda_dll_dirs() -> None:
    """pip-installed NVIDIA libs are not on PATH on Windows; register their bin folders."""
    try:
        import nvidia  # type: ignore
    except ImportError:
        return
    for base in getattr(nvidia, "__path__", []):
        for sub in ("cublas", "cudnn"):
            bin_dir = Path(base) / sub / "bin"
            if bin_dir.is_dir():
                os.add_dll_directory(str(bin_dir))
                os.environ["PATH"] = str(bin_dir) + os.pathsep + os.environ["PATH"]


def load_audio(path: Path):
    """Decode to 16 kHz mono float32 with ffmpeg (avoids the PyAV/faster-whisper version clash)."""
    import subprocess
    import numpy as np
    ff = r"C:\Users\hirth\AppData\Local\Programs\ChatCut\ffmpeg.exe"
    raw = subprocess.run([ff, "-v", "error", "-i", str(path), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("audio_dir")
    ap.add_argument("out_dir")
    ap.add_argument("--model", default="large-v3")
    ap.add_argument("--lang", default="ta")
    ap.add_argument("--prompt", default="Tanglish talk. YouTube, subscribers, video, editing, content, creator, consistency, mistakes.")
    args = ap.parse_args()

    add_cuda_dll_dirs()
    from faster_whisper import WhisperModel

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    try:
        model = WhisperModel(args.model, device="cuda", compute_type="int8_float16")
        device = "cuda"
    except Exception as exc:  # no usable GPU: fall back to CPU (slower)
        print(f"GPU unavailable ({exc}); using CPU", file=sys.stderr)
        model = WhisperModel(args.model, device="cpu", compute_type="int8")
        device = "cpu"

    files = sorted(p for p in Path(args.audio_dir).iterdir() if p.suffix.lower() in {".wav", ".mp3", ".m4a", ".mp4"})
    total_t = time.time()
    for f in files:
        t0 = time.time()
        segs, info = model.transcribe(
            load_audio(f), language=args.lang, word_timestamps=True, vad_filter=True,
            beam_size=5, condition_on_previous_text=False,  # avoids repetition loops
            initial_prompt=args.prompt,
        )
        data = {"file": f.name, "duration": info.duration, "language": info.language, "device": device, "segments": []}
        for s in segs:
            data["segments"].append({
                "start": round(s.start, 3), "end": round(s.end, 3), "text": s.text.strip(),
                "words": [{"start": round(w.start, 3), "end": round(w.end, 3), "word": w.word.strip(), "p": round(w.probability, 3)} for w in (s.words or [])],
            })
        (out / f"{f.stem}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{f.name}: {info.duration:.1f}s audio in {time.time() - t0:.1f}s ({device})", flush=True)
    print(f"TOTAL {time.time() - total_t:.1f}s for {len(files)} files", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
