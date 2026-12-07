#!/usr/bin/env python3
"""Phase 4 helper: words + config -> editorial grid + EDL draft (edl.json).

Builds, deterministically (seeded): V1 cuts, proof overlays, montage, motion-graphic windows,
event-bound SFX, intensity levels, and an interrupt-gap audit.

Usage:
  python build_grid.py --words words.json --out ./out [--duration 35] [--seed 7]
                       [--markers markers.json] [--overlays overlays.json] [--config style_config.yaml]

markers.json  (content-triggered SFX the script cannot infer): [{"t": 7.1, "event": "message_event"}]
overlays.json (your real captures, in order):                  [{"source": "whatsapp.png", "type": "own_chat_capture"}]
Requires: pip install pyyaml
"""
import argparse, json, random, statistics
from pathlib import Path
import yaml

DEFAULT_CFG = Path(__file__).resolve().parents[2] / "tharun-orchestrator" / "resources" / "style_config.yaml"


def beat_of(t, total, beats):
    p = t / total
    for name, (a, b) in beats.items():
        if a <= p < b:
            return name
    return "cta"


def cut_boundaries(words):
    """Best places to cut = the gap between words (midpoint), plus the final word end."""
    b = [(x["end_s"] + y["start_s"]) / 2 for x, y in zip(words, words[1:])]
    return b + [words[-1]["end_s"]]


def build_cuts(words, cfg, total, rng):
    cd = cfg["cadence"]; fps = cfg["canvas"]["fps"]
    bounds = cut_boundaries(words) if cd["cut_snap"] == "nearest_word_boundary" else []
    cuts, t = [], 0.0
    while t < total - 1e-6:
        base = cd["hook_interval_s"] if t < cd["hook_zone_pct"] * total else cd["target_cut_interval_s"]
        j = cd["interval_jitter_pct"] / 100.0
        want = t + base * (1 + rng.uniform(-j, j))
        near = [x for x in bounds if abs(x - want) <= cd["cut_snap_window_s"] and x > t]
        end = min(near, key=lambda x: abs(x - want)) if near else want
        end = min(max(end, t + cd["clip_len_s"]["min"]), t + cd["clip_len_s"]["max"])
        if total - end < cd["clip_len_s"]["min"]:
            end = total
        cuts.append((t, min(end, total)))
        t = end
    return cuts


def frames(sec, fps):
    return int(round(sec * fps))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--words", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--duration", type=float)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--markers")
    ap.add_argument("--overlays")
    ap.add_argument("--config", default=str(DEFAULT_CFG))
    a = ap.parse_args()

    cfg = yaml.safe_load(open(a.config, encoding="utf-8"))
    words = json.load(open(a.words, encoding="utf-8"))
    fps = cfg["canvas"]["fps"]
    total = a.duration or cfg["duration"]["target_s"]
    lo, hi = cfg["duration"]["allowed_range_s"]
    if not lo <= total <= hi:
        raise SystemExit(f"duration {total}s outside allowed range {lo}-{hi}s")
    rng = random.Random(a.seed)
    beats = cfg["beats"]; inten = cfg["intensity"]
    items = []

    # ---- V1 cuts ----
    cuts = build_cuts(words, cfg, total, rng)
    pi = cfg["cadence"]["punch_in"]
    for k, (s, e) in enumerate(cuts, 1):
        bt = beat_of(s, total, beats)
        scale = (pi["scale_from"], pi["scale_to"])[(k % 2) == 0] if pi["enabled"] and pi["alternate_per_cut"] else pi["scale_to"]
        items.append({"id": f"V1-C{k:02d}", "track": "V1", "kind": "cut", "start_f": frames(s, fps),
                      "end_f": frames(e, fps), "source": "PRIMARY_FOOTAGE", "beat": bt,
                      "intensity": max(1, inten[bt] - 2), "punch_scale": scale,
                      "created_by_rule": "cadence.target_cut_interval_s + hook_interval_s + cut_snap", "locked": False})
    cut_starts = [s for s, _ in cuts]

    # ---- proof overlays, anchored to cut starts so overlay_in coincides with a cut ----
    po = cfg["overlays"]["proof"]
    n = round(sum(po["count_per_35s"]) / 2 * total / 35)
    user_ov = json.load(open(a.overlays, encoding="utf-8")) if a.overlays else []
    n = max(n, len(user_ov)) if user_ov else n
    zone_a, zone_b = beats["friction"][0] * total, beats["proof"][1] * total
    ovl_len = sum(po["len_s"]) / 2
    ov = []
    for i in range(n):
        want = zone_a + (zone_b - zone_a) * (i + 0.5) / n
        s = min(cut_starts, key=lambda x: abs(x - want))
        if ov and s - ov[-1][0] < ovl_len + 0.3:
            continue
        ov.append((s, min(s + ovl_len, total)))
    for k, (s, e) in enumerate(ov, 1):
        src = user_ov[k - 1] if k - 1 < len(user_ov) else {"source": "TBD_OWN_CAPTURE", "type": "own_screenshot"}
        bt = beat_of(s, total, beats)
        items.append({"id": f"OV-P{k:02d}", "track": "OV-P", "kind": "proof_overlay", "start_f": frames(s, fps),
                      "end_f": frames(e, fps), "source": src["source"], "source_type": src["type"], "beat": bt,
                      "intensity": inten[bt], "created_by_rule": "overlays.proof", "locked": False})

    # ---- montage ----
    mo = cfg["overlays"]["montage"]; m_s = m_e = None
    if mo["enabled"]:
        m_s = mo["start_pct"] * total; m_e = min(m_s + mo["len_s"], total)
        step = (m_e - m_s) / mo["stills"]
        for k in range(mo["stills"]):
            items.append({"id": f"OV-M{k+1:02d}", "track": "OV-M", "kind": "montage_still",
                          "start_f": frames(m_s + k * step, fps), "end_f": frames(m_s + (k + 1) * step, fps),
                          "source": "TBD_OWN_STILL", "source_type": "own_screenshot", "beat": "proof",
                          "intensity": inten["proof"], "created_by_rule": "overlays.montage", "locked": False})

    # ---- motion-graphic windows ----
    mg = cfg["overlays"]["motion_graphics"]
    for k, key in enumerate(["hook_title", "section_header", "cta_pill"], 1):
        s, e = (x * total for x in mg[key]["window_pct"])
        tpl = mg["cta_pill_template"] if key == "cta_pill" else "TBD_LIBRARY_TEMPLATE"
        bt = beat_of(s, total, beats)
        items.append({"id": f"TXT3-M{k:02d}" if key == "cta_pill" else f"TXT2-M{k:02d}",
                      "track": "TXT3" if key == "cta_pill" else "TXT2", "kind": "motion_graphic", "slot": key,
                      "start_f": frames(s, fps), "end_f": frames(e, fps), "source": tpl, "beat": bt,
                      "intensity": inten[bt], "created_by_rule": f"overlays.motion_graphics.{key}", "locked": False})

    # ---- markers + SFX events (Law 3: every SFX has a parent) ----
    cta_s = beats["cta"][0] * total
    mk = [("hook_start", 0.0), ("cta_start", cta_s), ("friction_start", beats["friction"][0] * total)]
    mk_items = {}
    for k, (name, t) in enumerate(mk, 1):
        mid = f"MK-M{k:02d}"; mk_items[name] = mid
        items.append({"id": mid, "track": "MK", "kind": "marker", "name": name, "start_f": frames(t, fps),
                      "end_f": frames(t, fps), "created_by_rule": "beats", "locked": False})
    ev = cfg["sfx"]["events"]; lead = cfg["sfx"]["lead_frames"]
    cand = [("hook_open", 0.0, "MK-M01", 5)]
    cand.append(("problem_statement", beats["friction"][0] * total, "MK-M03", inten["friction"]))
    for it in [x for x in items if x["kind"] == "proof_overlay"]:
        cand.append(("overlay_in", it["start_f"] / fps, it["id"], it["intensity"]))
    first_ov = next((x for x in items if x["kind"] == "proof_overlay"), None)
    if first_ov:
        cand.append(("screenshot_flash", first_ov["start_f"] / fps, first_ov["id"], first_ov["intensity"]))
    cand.append(("pre_cta_riser", max(cta_s - cfg["sfx"]["riser_lead_s"], 0), "MK-M02", 5))
    cand.append(("final_transition", m_e if m_e else cta_s, "MK-M02", 5))
    if a.markers:
        for i, m in enumerate(json.load(open(a.markers, encoding="utf-8")), 1):
            pid = f"MK-U{i:02d}"
            items.append({"id": pid, "track": "MK", "kind": "marker", "name": m["event"], "start_f": frames(m["t"], fps),
                          "end_f": frames(m["t"], fps), "created_by_rule": "user markers", "locked": False})
            cand.append((m["event"], m["t"], pid, inten[beat_of(m["t"], total, beats)]))

    required = set(cfg["sfx"]["required_events"]); prio = cfg["sfx"]["drop_priority"]
    order = sorted(cand, key=lambda c: (c[0] not in required, prio.index(c[0]) if c[0] in prio else 99))
    # required first, then by reverse drop priority (least droppable first) -> we keep from the end of prio list
    order = [c for c in order if c[0] in required] + sorted([c for c in order if c[0] not in required],
             key=lambda c: -(prio.index(c[0]) if c[0] in prio else 99))
    kept, per10, dropped = [], {}, []
    mx = cfg["sfx"]["density_per_10s"][1]; gap = cfg["sfx"]["min_spacing_s"]
    for c in order:
        name, t = c[0], c[1]
        ok = all(abs(t - k[1]) >= gap for k in kept)
        bucket = int(t // 10)
        if c[0] not in required and (not ok or per10.get(bucket, 0) >= mx):
            dropped.append(name + f"@{t:.1f}s"); continue
        kept.append(c); per10[bucket] = per10.get(bucket, 0) + 1
    for k, (name, t, pid, lvl) in enumerate(sorted(kept, key=lambda c: c[1]), 1):
        items.append({"id": f"A3-S{k:02d}", "track": "A3", "kind": "sfx", "event": name, "parent_id": pid,
                      "start_f": max(0, frames(t, fps) + lead), "end_f": max(0, frames(t, fps) + lead) + fps // 2,
                      "source": ev[name], "intensity": lvl, "created_by_rule": f"sfx.events.{name}", "locked": False})

    # ---- Law 2: cap level-5 events per 10 s (never CTA, never required) ----
    cap = inten["max_level5_per_10s"]
    for b in range(int(total // 10) + 1):
        l5 = [x for x in items if x.get("intensity") == 5 and x["track"] != "V1" and int(x["start_f"] / fps // 10) == b
              and x.get("event") not in required and beat_of(x["start_f"] / fps, total, beats) != "cta"]
        for x in l5[cap:]:
            x["intensity"] = 4

    # ---- Law 1: interrupt-gap audit (insert punch-in markers if a gap is too long) ----
    inter = sorted({0.0, total} | {x["start_f"] / fps for x in items if x["track"] in ("V1", "OV-P", "OV-M", "TXT2", "TXT3", "A3")})
    maxgap = cfg["cadence"]["max_gap_without_interrupt_s"]; added = 0; changed = True
    while changed:
        changed = False
        for x, y in zip(inter, inter[1:]):
            if y - x > maxgap + 1e-6:
                mid = (x + y) / 2; added += 1; changed = True
                items.append({"id": f"V1-Z{added:02d}", "track": "V1", "kind": "punch_in", "start_f": frames(mid, fps),
                              "end_f": frames(mid, fps) + fps, "beat": beat_of(mid, total, beats), "intensity": 2,
                              "created_by_rule": "cadence.max_gap_without_interrupt_s", "locked": False})
                inter = sorted(set(inter) | {mid}); break

    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    json.dump(items, open(out / "edl.json", "w", encoding="utf-8"), indent=2)
    lens = [(x["end_f"] - x["start_f"]) / fps for x in items if x["kind"] == "cut"]
    grid = {"duration_s": total, "fps": fps, "seed": a.seed,
            "beat_map_s": {k: [round(v[0] * total, 2), round(v[1] * total, 2)] for k, v in beats.items()},
            "v1_cuts": len(lens), "clip_len_s": {"min": round(min(lens), 2), "median": round(statistics.median(lens), 2),
                                                 "mean": round(statistics.mean(lens), 2), "max": round(max(lens), 2)},
            "sfx_kept": len([x for x in items if x["kind"] == "sfx"]), "sfx_dropped": dropped,
            "interrupt_punch_ins_added": added}
    json.dump(grid, open(out / "grid_summary.json", "w", encoding="utf-8"), indent=2)
    print(json.dumps(grid, indent=2))


if __name__ == "__main__":
    main()
