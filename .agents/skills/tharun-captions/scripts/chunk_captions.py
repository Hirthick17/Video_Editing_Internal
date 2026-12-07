#!/usr/bin/env python3
"""Phase 3 helper: word timestamps -> 3-word caption cards, SRT, and ChatCut subtitle payload.

Usage:
  python chunk_captions.py --words words.json --out ./out [--config style_config.yaml]

words.json: [{"word": "Still", "start_s": 0.12, "end_s": 0.40}, ...]  (monotonic)
Outputs in --out: captions.json, captions.srt, subtitle_payload.json
Requires: pip install pyyaml
"""
import argparse, json, sys
from pathlib import Path
import yaml

DEFAULT_CFG = Path(__file__).resolve().parents[2] / "tharun-orchestrator" / "resources" / "style_config.yaml"


def load_cfg(p):
    return yaml.safe_load(open(p, encoding="utf-8"))


def srt_time(sec):
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_cards(words, cfg):
    cap = cfg["captions"]
    n, fps = cap["chunk_words"], cfg["canvas"]["fps"]
    off = cap.get("sync_offset_ms", 0) / 1000.0
    for a, b in zip(words, words[1:]):
        if b["start_s"] < a["start_s"]:
            sys.exit("ERROR: word timestamps are not monotonic")
    cards = []
    for i in range(0, len(words), n):
        g = words[i:i + n]   # remainder_rule: a trailing 1-2 word group stays its own final card
        cards.append({"text": " ".join(w["word"] for w in g),
                      "start_s": max(0.0, g[0]["start_s"] + off),
                      "end_s": g[-1]["end_s"] + off,
                      "word_count": len(g)})
    # enforce non-overlap, then align to frames
    for a, b in zip(cards, cards[1:]):
        if a["end_s"] > b["start_s"]:
            a["end_s"] = b["start_s"]
    for k, c in enumerate(cards, 1):
        c["id"] = f"TXT1-W{k:03d}"
        c["start_f"] = round(c["start_s"] * fps)
        c["end_f"] = max(round(c["end_s"] * fps), c["start_f"] + 1)
        c["created_by_rule"] = "captions.chunk_words"
    return cards


def payload(cfg):
    c = cfg["captions"]
    en, ex = c["animation"]["enter"], c["animation"]["exit"]
    return {
        "fontFamily": c["font"]["family"], "fontSize": c["font"]["size"],
        "fontStyle": {"weight": str(c["font"]["weight"])},
        "letterSpacing": c["font"]["letter_spacing"], "color": c["color"],
        "strokeColor": c["stroke"]["color"], "strokeWidth": c["stroke"]["width_px"],
        "textShadow": c["shadow"], "align": c["align"], "verticalAlign": c["vertical_align"],
        "activeToken": {"color": c["active_token_color"], "background": None},
        "reveal": {"mode": c["reveal"]["mode"], "unit": c["reveal"]["unit"]},
        "token": {"animation": {
            "enter": {"durationMs": en["duration_ms"], "easing": en["easing"], "keyframes": [
                {"offset": 0, "opacity": en["from"]["opacity"],
                 "transform": {"scale": en["from"]["scale"], "translateY": en["from"]["translate_y"]}},
                {"offset": 1, "opacity": 1, "transform": {"scale": 1.0, "translateY": "0em"}}]},
            "exit": {"durationMs": ex["duration_ms"], "easing": ex["easing"], "keyframes": [
                {"offset": 0, "opacity": 1, "transform": {"scale": 1.0}},
                {"offset": 1, "opacity": ex["to"]["opacity"], "transform": {"scale": ex["to"]["scale"]}}]}}}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--words", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--config", default=str(DEFAULT_CFG))
    a = ap.parse_args()
    cfg = load_cfg(a.config)
    words = json.load(open(a.words, encoding="utf-8"))
    cards = build_cards(words, cfg)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    json.dump(cards, open(out / "captions.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    with open(out / "captions.srt", "w", encoding="utf-8") as f:
        fps = cfg["canvas"]["fps"]
        for i, c in enumerate(cards, 1):
            f.write(f"{i}\n{srt_time(c['start_f']/fps)} --> {srt_time(c['end_f']/fps)}\n{c['text']}\n\n")
    json.dump(payload(cfg), open(out / "subtitle_payload.json", "w", encoding="utf-8"), indent=2)
    print(f"{len(cards)} cards -> {out}")


if __name__ == "__main__":
    main()
