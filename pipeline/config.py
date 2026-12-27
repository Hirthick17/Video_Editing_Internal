"""One place for machine-specific paths. Every pipeline script imports from here.

Values come from (first match wins): the environment, then `.env` in the repo root, then defaults.
Run `setup.ps1` once to create `.env` from `.env.example`.

    from config import FFMPEG, FFPROBE, MEDIA_ROOT, HF_CACHE, env
"""
import os
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def _load_dotenv() -> dict:
    vals = {}
    for p in (REPO / ".env", REPO.parent / ".env"):
        if p.is_file():
            for line in p.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    vals.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    return vals


_DOTENV = _load_dotenv()


def env(name: str, default: str = "") -> str:
    return os.environ.get(name) or _DOTENV.get(name) or default


def _find_tool(name: str, override: str) -> str:
    if env(override):
        return env(override)
    chatcut = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "ChatCut" / f"{name}.exe"
    if chatcut.is_file():
        return str(chatcut)
    return shutil.which(name) or name


FFMPEG = _find_tool("ffmpeg", "FFMPEG")
FFPROBE = _find_tool("ffprobe", "FFPROBE")
MEDIA_ROOT = Path(env("MEDIA_ROOT", str(REPO / "media")))
HF_CACHE = Path(env("HF_CACHE", str(MEDIA_ROOT / "hf-cache")))
