"""Record the /pgvoice survey being tapped, phone-sized and sharp, for promo videos.

Runs against a LOCAL LupFut server with a throwaway database (never the live site: a finished survey
would add a fake answer to the real numbers). Taps show as a soft ring so viewers see where the thumb went.
Usage: <venv python> record_pgvoice.py [base_url] [out_dir]
Output: <out_dir>/pgvoice_1170x2532.mp4 (30 fps, H.264) and marks.json (second at which each step starts).
Persona at the end: The Smart Planner (budget first, no freedom picks, no high meetup ratings).
"""
import base64
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "pipeline"))
from config import FFMPEG, MEDIA_ROOT  # noqa: E402

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:4200"
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else str(MEDIA_ROOT / r"captures\pgvoice"))
FF = FFMPEG
W, H, DSF = 390, 844, 3   # phone viewport; 3x pixels → 1170x2532
FRAMES = OUT / "frames"
FRAMES.mkdir(parents=True, exist_ok=True)
for old in FRAMES.glob("*.jpg"):
    old.unlink()

RING = """
addEventListener('pointerdown', (e) => {
  const d = document.createElement('div');
  d.style.cssText = `position:fixed;left:${e.clientX - 28}px;top:${e.clientY - 28}px;width:56px;height:56px;border-radius:50%;
    background:rgba(255,255,255,.35);border:3px solid rgba(119,0,244,.9);pointer-events:none;z-index:99999;
    transition:transform .45s cubic-bezier(.22,1,.36,1),opacity .45s;transform:scale(.6)`;
  document.documentElement.appendChild(d);
  requestAnimationFrame(() => { d.style.transform = 'scale(1.15)'; d.style.opacity = '0'; });
  setTimeout(() => d.remove(), 600);
}, true);
"""

marks: dict[str, float] = {}
shots: list[tuple[float, Path]] = []
with sync_playwright() as pw:
    b = pw.chromium.launch(args=[f"--force-device-scale-factor={DSF}"])   # without it the screencast sends 390x844
    ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=DSF, is_mobile=True, has_touch=True)
    ctx.add_init_script(RING)
    p = ctx.new_page()
    # Playwright's own video draws the page small in one corner at 3x; Chrome's screencast with the flag above sends 1170x2532.
    cdp = ctx.new_cdp_session(p)

    def frame(e):
        f = FRAMES / f"{len(shots):05d}.jpg"
        f.write_bytes(base64.b64decode(e["data"]))
        shots.append((time.time(), f))
        cdp.send("Page.screencastFrameAck", {"sessionId": e["sessionId"]})

    cdp.on("Page.screencastFrame", frame)
    t0 = time.time()
    mark = lambda k: (marks.setdefault(k, round(time.time() - t0, 2)), print("step", k, flush=True))
    pause = lambda s=0.9: p.wait_for_timeout(int(s * 1000))
    tap = lambda loc: (loc.scroll_into_view_if_needed(), pause(0.35), loc.tap(), pause(0.55))

    def nxt():
        c = p.locator(".pv-cta")
        if not c.is_enabled():
            p.screenshot(path=str(OUT / "stuck.png"))
            raise SystemExit("Next is disabled on: " + p.locator(".pv-q").first.inner_text())
        tap(c)

    def then(text: str):
        """Single-answer screens move on by themselves; press Continue only if that has not happened."""
        try:
            p.wait_for_selector(f"text={text}", timeout=2200)
        except Exception:
            nxt()
            p.wait_for_selector(f"text={text}")

    def slide(steps: int):
        r = p.locator("input[type=range]").first
        r.scroll_into_view_if_needed(); pause(0.4); bx = r.bounding_box()
        r.tap(position={"x": bx["width"] * 0.5, "y": bx["height"] / 2}); pause(0.35)   # thumb on the handle (a tap there alone does not answer)
        for _ in range(steps):
            r.press("ArrowRight"); pause(0.22)                                            # then it slides up, visibly

    p.goto(BASE + "/pgvoice?r=video")
    p.wait_for_selector("text=Your PG")
    cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92, "maxWidth": W * DSF, "maxHeight": H * DSF, "everyNthFrame": 1})
    pause(1.6); mark("start")
    tap(p.get_by_role("button", name="Start", exact=False).first)
    p.wait_for_selector(".pv-q"); pause(0.8); mark("q1")
    tap(p.locator(".pv-opt", has_text="In a PG")); then("What matters most"); pause(0.6); mark("q2")
    for t in ("Budget", "Food", "Safety"):
        tap(p.locator(".pv-opt", has_text=t))
    pause(0.6); nxt()
    p.wait_for_selector("text=Monthly budget"); pause(0.5); mark("q3")
    tap(p.locator(".pv-opt", has_text="6k – 8k")); pause(0.5); nxt()
    p.wait_for_selector("text=study space"); mark("q4"); tap(p.locator(".pv-stars button").nth(2)); pause(0.4); nxt()
    p.wait_for_selector("text=your roommate"); mark("q5"); tap(p.locator(".pv-stars button").nth(3)); pause(0.4); nxt()
    p.wait_for_selector("text=should a PG allow"); mark("q6")
    for t in ("Tea & snacks", "Food delivery"):
        tap(p.locator(".pv-opt", has_text=t))
    nxt()
    p.wait_for_selector("text=never hide"); mark("q7"); tap(p.locator(".pv-opt", has_text="Full cost")); then("finding a PG"); pause(0.5); mark("q8")
    slide(2); pause(0.6); mark("slider_done")
    for t in ("Hidden charges", "Deposit lost"):
        tap(p.locator(".pv-opt", has_text=t))
    nxt()
    p.wait_for_selector("text=convincing your parents"); mark("q9")
    slide(2)
    for t in ("Safety", "Money loss"):
        tap(p.locator(".pv-field").nth(1).locator(".pv-opt", has_text=t))
    nxt()
    p.wait_for_selector("text=Would you use"); mark("q10")
    tap(p.locator(".pv-grid > *", has_text="Movie nights").locator(".pv-gstars button").nth(2)); nxt()   # 3 stars keeps the Smart Planner profile
    p.wait_for_selector(".pv-q"); mark("q11"); tap(p.locator(".pv-opt", has_text="Deposit back")); then("One thing you would change"); mark("q12"); nxt()
    p.wait_for_selector("input[type=email]"); mark("email")
    p.locator("input[type=email]").type("student@example.com", delay=55); pause(0.6); nxt()
    p.wait_for_selector("text=Smart Planner", timeout=15000); mark("result"); pause(4.0)
    mark("end")
    cdp.send("Page.stopScreencast")
    ctx.close(); b.close()

# Frames arrive only when the screen changes: give each its real duration, then resample to 30 fps.
lst = OUT / "frames.txt"
with lst.open("w") as fh:
    for k, (t, f) in enumerate(shots):
        nt = shots[k + 1][0] if k + 1 < len(shots) else t + 1.0
        fh.write(f"file '{f.as_posix()}'\nduration {max(nt - t, 0.001):.4f}\n")
    fh.write(f"file '{shots[-1][1].as_posix()}'\n")
out = OUT / f"pgvoice_{W * DSF}x{H * DSF}.mp4"
subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                "-vf", f"fps=30,scale={W * DSF}:{H * DSF}:flags=lanczos,format=yuv420p", "-c:v", "libopenh264", "-b:v", "12M", str(out)], check=True)
off = shots[0][0] - t0   # the video starts at the first frame
marks = {k: round(v - off, 2) for k, v in marks.items()}
(OUT / "marks.json").write_text(json.dumps(marks, indent=1))
print(out, len(shots), "frames", marks)
