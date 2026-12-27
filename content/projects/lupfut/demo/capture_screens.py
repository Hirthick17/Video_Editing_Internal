"""Capture LupFut dashboard screens from the LOCAL demo server (fake data) for demo videos.

Run with the D: venv and PLAYWRIGHT_BROWSERS_PATH=<MEDIA_ROOT>\\playwright.
Output: <MEDIA_ROOT>\\footage\\lupfut-demo-01\\screens\\<name>.png (1920x1080 viewport @2x) + a log of
each page's visible text (to verify claims before they go in the video).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "pipeline"))
from config import FFMPEG, MEDIA_ROOT  # noqa: E402

from playwright.sync_api import sync_playwright

BASE = "http://localhost:4100"
OUT = Path(str(MEDIA_ROOT / r"footage\lupfut-demo-01\screens"))
OUT.mkdir(parents=True, exist_ok=True)
cfg = json.loads(Path(str(MEDIA_ROOT / r"demo-db\demo.env.json")).read_text(encoding="utf-8-sig"))
PAGES = [("overview", "/dashboard#/overview"), ("rooms", "/dashboard#/rooms"), ("tenants", "/dashboard#/tenants"),
         ("attendance", "/dashboard#/attendance"), ("invoices", "/dashboard#/invoices"), ("finder", "/dashboard#/finder"),
         ("find", "/find"), ("find_pg", "/find#/pg/lupfut-test-pg")]

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=2)
    pg = ctx.new_page()
    # Log in through the API with the local demo owner (test values from demo-db, localhost only).
    r = pg.request.post(f"{BASE}/api/auth/login", data={"phone": cfg["OWNER_PHONE"], "password": cfg["OWNER_PASSWORD"]})
    assert r.ok, r.status
    texts = {}
    for name, path in PAGES:
        pg.goto(BASE + path, wait_until="networkidle")
        pg.wait_for_timeout(1200)
        pg.screenshot(path=str(OUT / f"{name}.png"))
        texts[name] = pg.inner_text("body")[:1500]
        print("captured", name)
    # Invoice PDF for one tenant (November) and the whole month
    inv = pg.request.get(f"{BASE}/api/billing/invoices?month=2026-11").json()
    lst = inv.get("invoices") if isinstance(inv, dict) else inv
    if lst:
        one = pg.request.get(f"{BASE}/api/billing/invoices/{lst[0]['id']}/pdf")
        (OUT / "invoice_one.pdf").write_bytes(one.body())
        allm = pg.request.get(f"{BASE}/api/billing/months/2026-11/invoices.pdf")
        (OUT / "invoice_month.pdf").write_bytes(allm.body())
        print("pdfs", one.status, allm.status, len(lst), "invoices")
    (OUT / "page_text.json").write_text(json.dumps(texts, indent=1, ensure_ascii=False), encoding="utf-8")
    b.close()
