"""Gemini text-to-speech → WAV (free API key; website demos only, per AGENTS.md).

Usage: <venv python> pipeline/gemini_tts.py "<text or @file.txt>" <out.wav> [--voice Fenrir] [--model gemini-2.5-flash-preview-tts] [--style "..."]
Key: GEMINI_API_KEY from video-editor/.env (git-ignored) or the environment. The key is never printed.
"""
import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.request
import wave
from pathlib import Path

ENV = Path(__file__).resolve().parents[2] / ".env"


def key() -> str:
    if os.environ.get("GEMINI_API_KEY"):
        return os.environ["GEMINI_API_KEY"].strip()
    for line in ENV.read_text(encoding="utf-8").splitlines():
        if line.startswith("GEMINI_API_KEY="):
            return line.split("=", 1)[1].strip()
    sys.exit("GEMINI_API_KEY not set")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("text")
    ap.add_argument("out")
    ap.add_argument("--voice", default="Fenrir")
    ap.add_argument("--model", default="gemini-2.5-flash-preview-tts")
    ap.add_argument("--style", default="Say this like a confident, high-energy product launch voiceover, fast and punchy:")
    a = ap.parse_args()
    text = Path(a.text[1:]).read_text(encoding="utf-8") if a.text.startswith("@") else a.text
    body = {"contents": [{"parts": [{"text": f"{a.style}\n{text}"}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": a.voice}}}}}
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{a.model}:generateContent",
        data=json.dumps(body).encode(), headers={"x-goog-api-key": key(), "Content-Type": "application/json"})
    try:
        d = json.load(urllib.request.urlopen(req, timeout=120))
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read()[:300]!r}")
    pcm = base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with wave.open(a.out, "wb") as w:  # Gemini TTS returns 24 kHz 16-bit mono PCM
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(24000)
        w.writeframes(pcm)
    print(f"{a.out}: {len(pcm) / 48000:.2f}s, voice {a.voice}, model {a.model}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
