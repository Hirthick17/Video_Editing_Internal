#!/usr/bin/env python3
"""Phase 6 helper: measure an EDL against STYLE_CONFIG and print a report (markdown).

Every line is PASS / FAIL / MANUAL (cannot be measured from the EDL — a human or ChatCut readback must fill it).
Exit code 1 if any FAIL.

Usage:
  python audit_edl.py --edl edl.json [--words words.json] [--captions captions.json] [--out 06_report.md]
Requires: pip install pyyaml
"""
import argparse, json, statistics, sys
from pathlib import Path
import yaml

DEFAULT_CFG = Path(__file__).resolve().parents[2] / "tharun-orchestrator" / "resources" / "style_config.yaml"
rows = []


def add(name, status, measured, rule):
    rows.append((name, status, measured, rule))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--edl", required=True)
    ap.add_argument("--words"); ap.add_argument("--captions")
    ap.add_argument("--out"); ap.add_argument("--config", default=str(DEFAULT_CFG))
    a = ap.parse_args()
    cfg = yaml.safe_load(open(a.config, encoding="utf-8"))
    edl = json.load(open(a.edl, encoding="utf-8"))
    fps = cfg["canvas"]["fps"]; cd = cfg["cadence"]; tol = cfg["sfx"]["pair_tolerance_frames"]
    by_id = {x["id"]: x for x in edl}
    v1 = sorted([x for x in edl if x["track"] == "V1" and x["kind"] == "cut"], key=lambda x: x["start_f"])

    # frame contiguity on V1
    gaps = sum(1 for x, y in zip(v1, v1[1:]) if y["start_f"] != x["end_f"])
    total_f = v1[-1]["end_f"] if v1 else 0
    target_f = round(cfg["duration"]["target_s"] * fps)
    add("V1 contiguity", "PASS" if gaps == 0 and v1 and v1[0]["start_f"] == 0 else "FAIL",
        f"{gaps} gaps/overlaps; {total_f} frames (target {target_f})", "no gaps, starts at 0")

    # clip lengths
    lens = [(x["end_f"] - x["start_f"]) / fps for x in v1]
    if lens:
        covers = [x for x in edl if x["kind"] in ("proof_overlay", "punch_in")]
        bad = []
        for x, l in zip(v1, lens):
            if l < cd["clip_len_s"]["min"] - 1e-6 or l > cd["long_hold_max_s"] + 1e-6:
                bad.append(x["id"])
            elif l > cd["clip_len_s"]["max"] + 1e-6:
                if not any(c["start_f"] < x["end_f"] and c["end_f"] > x["start_f"] for c in covers):
                    bad.append(x["id"])
        add("V1 clip lengths", "PASS" if not bad else "FAIL",
            f"min {min(lens):.2f} / median {statistics.median(lens):.2f} / mean {statistics.mean(lens):.2f} / max {max(lens):.2f}s; violations: {bad or 'none'}",
            f"{cd['clip_len_s']['min']}-{cd['clip_len_s']['max']}s (long holds to {cd['long_hold_max_s']}s only if covered)")
        add("Mean cut interval vs target", "PASS" if abs(statistics.mean(lens) - cd["target_cut_interval_s"]) <= 0.75 else "FAIL",
            f"mean {statistics.mean(lens):.2f}s vs target {cd['target_cut_interval_s']}s", "within ±0.75 s (jitter + snapping allowed)")

    # word-boundary snapping
    if a.words and v1:
        w = json.load(open(a.words, encoding="utf-8"))
        b = [(p["end_s"] + q["start_s"]) / 2 for p, q in zip(w, w[1:])] + [w[-1]["end_s"]]
        cuts = [x["start_f"] / fps for x in v1[1:]]
        snapped = sum(1 for c in cuts if min(abs(c - y) for y in b) <= 3 / fps)
        pct = 100 * snapped / max(1, len(cuts))
        add("Cuts snapped to word boundary", "PASS" if pct >= cfg["quality"]["snapped_cut_min_pct"] else "FAIL",
            f"{pct:.0f}% ({snapped}/{len(cuts)})", f">= {cfg['quality']['snapped_cut_min_pct']}%")
    else:
        add("Cuts snapped to word boundary", "MANUAL", "no --words given", "supply words.json")

    # interrupt gap
    ts = sorted({0.0, target_f / fps} | {x["start_f"] / fps for x in edl if x["track"] in ("V1", "OV-P", "OV-M", "TXT2", "TXT3", "A3")})
    mg = max(y - x for x, y in zip(ts, ts[1:]))
    add("Max interrupt gap", "PASS" if mg <= cd["max_gap_without_interrupt_s"] + 1e-6 else "FAIL",
        f"{mg:.2f}s", f"<= {cd['max_gap_without_interrupt_s']}s")

    # SFX pairing (Law 3)
    sfx = [x for x in edl if x["kind"] == "sfx"]
    orphans = []
    for s in sfx:
        p = by_id.get(s.get("parent_id"))
        if not p or abs((s["start_f"] - cfg["sfx"]["lead_frames"]) - p["start_f"]) > tol and s["event"] not in ("pre_cta_riser", "final_transition"):
            orphans.append(s["id"])
    unpaired = [x["id"] for x in edl if x["kind"] == "proof_overlay" and not any(s.get("parent_id") == x["id"] and s["event"] == "overlay_in" for s in sfx)]
    if not any(s["event"] == "hook_open" for s in sfx):
        unpaired.append("hook_open")
    add("SFX pairing (orphans / unpaired events)", "PASS" if not orphans and not unpaired else "FAIL",
        f"orphans {orphans or 0}; unpaired {unpaired or 0}",
        "every SFX has a parent within tolerance; every overlay_in/hook_open has an SFX (density rules may drop overlay_in -> review)")
    dens = {}
    for s in sfx:
        dens[int(s["start_f"] / fps // 10)] = dens.get(int(s["start_f"] / fps // 10), 0) + 1
    add("SFX density per 10 s", "PASS" if max(dens.values(), default=0) <= cfg["sfx"]["density_per_10s"][1] else "FAIL",
        f"max {max(dens.values(), default=0)} in a 10 s bucket", f"<= {cfg['sfx']['density_per_10s'][1]}")

    # intensity cap (Law 2) — hook/CTA beats and required events are exempt by design
    req = set(cfg["sfx"]["required_events"]); l5 = {}
    for x in edl:
        if x.get("intensity") == 5 and x["track"] != "V1" and x.get("event") not in req:
            t = x["start_f"] / fps
            if t / (target_f / fps) < cfg["beats"]["cta"][0]:
                k = int(t // 10); l5[k] = l5.get(k, 0) + 1
    add("Level-5 events per 10 s (non-CTA)", "PASS" if max(l5.values(), default=0) <= cfg["intensity"]["max_level5_per_10s"] else "FAIL",
        f"max {max(l5.values(), default=0)}", f"<= {cfg['intensity']['max_level5_per_10s']}")

    # compliance
    stock = [x for x in edl if x.get("source_type") == "stock"]
    svg = [x["id"] for x in edl if str(x.get("source", "")).lower().endswith(".svg")]
    add("Stock clips", "PASS" if len(stock) <= cfg["overlays"]["stock"]["max_clips"] else "FAIL", str(len(stock)), f"<= {cfg['overlays']['stock']['max_clips']}")
    add("Raw SVG on video tracks", "PASS" if not svg else "FAIL", str(svg or 0), "0")
    unresolved = [x["id"] for x in edl if "TBD" in str(x.get("source", "")) or "<" in str(x.get("source", ""))]
    add("Placeholders resolved", "PASS" if not unresolved else "FAIL", str(unresolved or "none"), "no TBD sources/template IDs left before export")

    # captions
    if a.captions and a.words:
        cards = json.load(open(a.captions, encoding="utf-8")); w = json.load(open(a.words, encoding="utf-8"))
        cov = sum(1 for x in w if any(c["start_s"] - 0.05 <= x["start_s"] <= c["end_s"] + 0.05 for c in cards))
        pct = 100 * cov / len(w)
        add("Caption coverage", "PASS" if pct >= cfg["captions"]["min_coverage_of_speech_pct"] else "FAIL", f"{pct:.0f}% of words", f">= {cfg['captions']['min_coverage_of_speech_pct']}%")
        wc = [c["word_count"] for c in cards]
        ok = all(n == cfg["captions"]["chunk_words"] for n in wc[:-1]) and wc[-1] <= cfg["captions"]["chunk_words"]
        add("Caption chunking", "PASS" if ok else "FAIL", f"{len(cards)} cards; last card {wc[-1]} words", f"{cfg['captions']['chunk_words']} words/card (final may be shorter)")
    else:
        add("Caption coverage / chunking", "MANUAL", "need --captions and --words", "supply both")

    for n, r in [("Resolution / FPS", f"{cfg['canvas']['width']}x{cfg['canvas']['height']} @ {fps}"),
                 ("Audio levels / ducking keyframes", "voice 0 dB, music ducked, no clipping"),
                 ("Caption bottom safe margin", f">= {cfg['captions']['safe_margin_bottom_px']}px"),
                 ("Music license", cfg["audio"]["music_source_rule"]),
                 ("Zero AI-diffusion imagery", "visual check")]:
        add(n, "MANUAL", "read back from ChatCut / human check", r)

    lines = ["# 06_report.md — measured critique", "", "| Check | Status | Measured | Rule |", "| :-- | :-: | :-- | :-- |"]
    lines += [f"| {n} | {s} | {m} | {r} |" for n, s, m, r in rows]
    fails = [n for n, s, *_ in rows if s == "FAIL"]
    lines += ["", f"**FAIL: {len(fails)}** {fails or ''}  |  **MANUAL: {sum(1 for r in rows if r[1]=='MANUAL')}**",
              "", "Style scorecard (>= %s): fill each dimension with a score AND cite a value from the table above." % cfg["quality"]["style_pass_score"],
              "", "| Dimension | Score | Evidence |", "| :-- | :-: | :-- |"]
    lines += [f"| {d} |  |  |" for d in ["Hook quality", "Cut rhythm", "Caption energy", "Motion-graphics relevance", "Sound impact"]]
    text = "\n".join(lines)
    print(text)
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
