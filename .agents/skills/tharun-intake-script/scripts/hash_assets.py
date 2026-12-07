#!/usr/bin/env python3
"""Phase 2 helper: SHA-256 manifest + intake guardrails for a project's asset folder.

Usage:
  python hash_assets.py --dir ./video-projects/<slug>/assets --out ./video-projects/<slug>/02_assets.json
Folder convention: put stock clips in a subfolder named "stock/". Everything else is treated as the creator's own media.
Guardrails (exit code 1 on violation): any .svg file; more than overlays.stock.max_clips files in stock/.
Warnings (manual): music files need a license check (audio.music_source_rule).
Requires: pip install pyyaml
"""
import argparse, hashlib, json, sys
from pathlib import Path
import yaml

DEFAULT_CFG = Path(__file__).resolve().parents[2] / "tharun-orchestrator" / "resources" / "style_config.yaml"
KINDS = {".mp4": "video", ".mov": "video", ".mkv": "video", ".mp3": "audio", ".wav": "audio", ".m4a": "audio",
         ".png": "image", ".jpg": "image", ".jpeg": "image", ".webp": "image", ".svg": "REJECTED_svg"}


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--config", default=str(DEFAULT_CFG))
    a = ap.parse_args()
    cfg = yaml.safe_load(open(a.config, encoding="utf-8"))
    root = Path(a.dir); assets, problems, warns = [], [], []
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        kind = KINDS.get(p.suffix.lower(), "other")
        stock = "stock" in [x.lower() for x in p.relative_to(root).parts[:-1]]
        assets.append({"path": str(p.relative_to(root)), "kind": kind, "stock": stock, "sha256": sha256(p), "bytes": p.stat().st_size})
        if kind == "REJECTED_svg":
            problems.append(f"SVG not allowed on video tracks: {p.name}")
        if kind == "audio":
            warns.append(f"music/voice license check needed ({cfg['audio']['music_source_rule']}): {p.name}")
    n_stock = sum(1 for x in assets if x["stock"])
    if n_stock > cfg["overlays"]["stock"]["max_clips"]:
        problems.append(f"{n_stock} stock files > max {cfg['overlays']['stock']['max_clips']}")
    out = {"assets": assets, "stock_count": n_stock, "problems": problems, "manual_checks": warns,
           "note": "AI-diffusion imagery cannot be detected by hash; confirm by provenance."}
    json.dump(out, open(a.out, "w", encoding="utf-8"), indent=2)
    print(json.dumps({k: out[k] for k in ("stock_count", "problems", "manual_checks")}, indent=2))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
