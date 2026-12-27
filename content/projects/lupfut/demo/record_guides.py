"""Record the LupFut owner guide and student guide (phone screens, real taps) from the LOCAL demo PG on port 4200.

Fake data only. Start <MEDIA_ROOT>\\demo-db-guide\\run.ps1 on an empty database, run seed_guide.py, then this.
Usage: record_guides.py <out_dir>   ->  LupFut_owner_guide.mp4, LupFut_student_guide.mp4 (1080x1920, 30 fps, silent)
"""
import base64, io, json, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "pipeline"))
from config import FFMPEG, MEDIA_ROOT  # noqa: E402
import av
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

B = "http://localhost:4200"; OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
cfg = json.loads(Path(str(MEDIA_ROOT / r"demo-db-guide\demo.env.json")).read_text(encoding="utf-8-sig"))
FONT = Path(r"D:\Projects\lupfut-site\node_modules\@fontsource-variable\inter\files\inter-latin-wght-normal.woff2").read_bytes()
W, H, S = 390, 844, 2
RING = """addEventListener('pointerdown',e=>{const d=document.createElement('div');d.style.cssText=`position:fixed;left:${e.clientX-26}px;top:${e.clientY-26}px;width:52px;height:52px;border-radius:50%;background:rgba(119,0,244,.22);border:3px solid rgba(119,0,244,.95);pointer-events:none;z-index:99999;transition:transform .5s,opacity .5s;transform:scale(.6)`;document.documentElement.appendChild(d);requestAnimationFrame(()=>{d.style.transform='scale(1.2)';d.style.opacity='0'});setTimeout(()=>d.remove(),650)},true);"""
clips = {"owner": [], "student": []}


class Rec:
    def __init__(self, ctx, who):
        self.p = ctx.new_page(); self.who = who; self.cdp = ctx.new_cdp_session(self.p); self.on = None
        self.cdp.on("Page.screencastFrame", self._f)

    def _f(self, e):
        if self.on is not None: self.on.append((time.time(), base64.b64decode(e["data"])))
        self.cdp.send("Page.screencastFrameAck", {"sessionId": e["sessionId"]})

    def start(self, title):
        self.on = []; self.t = time.time(); self.title = title
        self.on.append((self.t, self.p.screenshot(type="jpeg", quality=92)))
        self.cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92, "maxWidth": W * S, "maxHeight": H * S, "everyNthFrame": 1}); self.wait(1.3)

    def stop(self, hold=1.4):
        self.wait(hold); self.cdp.send("Page.stopScreencast"); fr = self.on; self.on = None
        clips[self.who].append((self.title, fr, time.time())); print(self.who, "|", self.title, "|", len(fr), "frames", round(time.time() - self.t, 1), "s", flush=True)

    def wait(self, s): self.p.wait_for_timeout(int(s * 1000))

    def tap(self, sel, after=1.0, **k):
        l = (self.p.locator(sel, **k) if isinstance(sel, str) else sel).first
        l.wait_for(timeout=8000)
        box = l.bounding_box()
        if box["y"] < 60 or box["y"] + box["height"] > H - 80:
            l.evaluate("e=>e.scrollIntoView({behavior:'smooth',block:'center'})"); self.wait(.8)
        self.wait(.45); l.tap(); self.wait(after)

    def type(self, sel, text, delay=70):
        l = self.p.locator(sel).first; l.tap(); self.wait(.3); l.press_sequentially(text, delay=delay); self.wait(.4)

    def scroll(self, y, s=1.6): self.p.evaluate("y=>scrollTo({top:y,behavior:'smooth'})", y); self.wait(s)
    def go(self, h): self.p.evaluate("h=>{location.hash=h}", h); self.wait(1.2); self.p.evaluate("scrollTo(0,0)")


def png():
    b = io.BytesIO(); Image.new("RGB", (600, 400), (216, 210, 226)).save(b, "PNG"); return b.getvalue()


with sync_playwright() as pw:
    b = pw.chromium.launch(args=[f"--force-device-scale-factor={S}"])
    def ctx():
        c = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=S, is_mobile=True, has_touch=True, locale="en-IN", timezone_id="Asia/Kolkata"); c.add_init_script(RING); return c
    o, t = Rec(ctx(), "owner"), Rec(ctx(), "student"); O = {"Origin": B}
    api = lambda r, m, u, **k: getattr(r.p.request, m)(B + "/api" + u, headers=O, **k)
    BTN = "button.lf-btn.block"

    tmp = b.new_context(); assert tmp.request.post(B + "/api/auth/login", headers=O, data={"phone": cfg["OWNER_PHONE"], "password": cfg["OWNER_PASSWORD"]}).ok
    for n in ("bunk5", "bed4", "dine1", "food5"):   # the app's own licensed sample photos
        im = io.BytesIO(); Image.open(rf"D:\Projects\pg-demo\dashboard\public\samples\{n}.webp").convert("RGB").save(im, "JPEG", quality=90)
        r = tmp.request.post(B + "/api/listing/photos", headers=O, multipart={"file": {"name": n + ".jpg", "mimeType": "image/jpeg", "buffer": im.getvalue()}}); print("photo", n, r.status)
    tmp.close()
    # owner 1-2
    o.p.goto(B + "/app#/owner"); o.wait(1.5); o.start("Sign in with your mobile number and password")
    o.type("input[autocomplete=username]", cfg["OWNER_PHONE"]); o.type("input[type=password]", cfg["OWNER_PASSWORD"], 25); o.tap(BTN, 1.6); o.stop(.6)
    o.start("See how many plates to cook today"); o.wait(2.2); o.scroll(330, 2.2); o.scroll(0, 1); o.stop(.6)

    # student 1
    code = api(o, "get", "/join-code").json(); t.p.goto(code["url"]); t.wait(1.5)
    t.start("Scan the PG's QR, then type your mobile number"); t.type("input[inputmode=tel]", "9000020108"); t.tap(BTN, 1.8); t.stop()

    # owner 3: approve
    o.p.reload(); o.wait(1.5); o.start("A new student joins: tap Approve"); o.tap("button.lf-home-tile:has-text('Join request')", 1.4); o.tap("button:has-text('Approve')", 1.8); o.stop()

    # student 2-3
    t.p.wait_for_selector("text=Choose your PIN", timeout=15000); t.wait(.6)
    t.start("Choose a 6-digit PIN you will remember"); P = t.p.locator("input[type=password]")
    for k in (0, 1): P.nth(k).tap(); P.nth(k).press_sequentially("246810", delay=110); t.wait(.3)
    t.tap(BTN, 2); t.stop()
    t.wait(3); t.start("Fill your details and photos, only once")
    F = lambda lab: f"label.lf-field:has(span:text-is(\"{lab}\")) >> css=input,textarea"
    t.p.get_by_label("Parent's mobile").first.tap(); t.p.get_by_label("Parent's mobile").first.press_sequentially("9000099999", delay=60)
    t.p.get_by_label("Degree / course / work").first.tap(); t.p.get_by_label("Degree / course / work").first.press_sequentially("B.Tech CSE, 2nd year", delay=45); t.wait(.5)
    h = t.p.evaluate("document.documentElement.scrollHeight"); t.scroll(h * .35, 1.8); t.scroll(h, 2.2); t.stop(.6)
    r = api(t, "put", "/t/profile", data={"parentMobile": "9000099999", "address": "Sample address, Chennai", "occupation": "B.Tech CSE, 2nd year", "aadhaar": "000000000000"}); assert r.ok, r.text()
    for k in ("photo", "aadhaar_front", "aadhaar_back"):
        r = api(t, "post", "/t/documents/" + k, multipart={"file": {"name": "a.png", "mimeType": "image/png", "buffer": png()}}); assert r.ok, r.text()
    t.p.reload(); t.wait(1.2)

    # owner 4: verify
    o.go("#/"); o.p.reload(); o.wait(1.2); o.start("Check their details once, then tap Verify")
    o.tap("nav button:has-text('Tenants'), .lf-tabbar button:has-text('Tenants'), button:has-text('Tenants')", 1.2); o.tap("button.lf-chip:has-text('To verify')", 1.2); o.tap(o.p.get_by_text("Hari N", exact=True), 1.8); o.tap("button:has-text('Verify Hari')", 1.8); o.stop()

    # student 4-9
    t.start("Owner verified you: install the app"); t.p.reload(); t.wait(2.6); t.tap("text=Continue in the browser", 1.6); t.stop(1.8)
    t.start("Not eating? Skip the meal before it is cooked"); t.tap("button.lf-tile:has-text('Skip a meal')", 1.2); t.tap(t.p.locator("button.lf-chip").nth(1), .8); t.tap("button.lf-chip:has-text('Dinner')", .8); t.tap(BTN, 2); t.stop(.8)
    t.go("#/"); t.start("Going home? Tell the PG with Staying out"); t.tap("button.lf-tile:has-text('Staying out')", 1.4); t.type("input[placeholder^='Going home']", "Going home for the weekend", 45); t.tap(BTN, 2); t.scroll(300, 1.4); t.stop(1)
    t.go("#/"); t.start("Something broken? Send a complaint"); t.tap("button.lf-tile:has-text('Complaint')", 1.2); t.tap("button.lf-chip:has-text('Wi-Fi')", .6); t.type("textarea", "Wi-Fi is not working in room 104", 45); t.tap(BTN, 2.2); t.stop()
    t.go("#/"); t.start("See your bills and download them"); t.tap("button.lf-tile:has-text('Invoices')", 2.4); t.stop(1.8)

    # owner 5-8
    o.go("#/"); o.p.reload(); o.wait(1.2); o.start("A complaint comes in: fix it, then tap Fixed"); o.tap("button.lf-home-tile:has-text('complaint')", 3); o.tap("button.lf-btn.sm:has-text('Fixed')", 2); o.stop()
    t.go("#/complaint"); t.p.reload(); t.wait(1.3); t.start("You can see when it is fixed"); t.scroll(400, 1.8); t.stop(1.6)
    o.go("#/"); o.start("Monthly bills are ready: rent, EB and mess"); o.tap("button:has-text('Bills')", 2.2); o.scroll(260, 2); o.scroll(0, 1); o.stop()
    pg = api(o, "get", "/listing").json(); r = o.p.request.post(B + f"/api/public/pgs/{pg['slug']}/enquiries", headers=O, data={"name": "Nithin R", "phone": "9000030001", "beds": 1, "message": "Is a bed free from January?"}); assert r.ok, r.text()
    o.go("#/more"); o.start("List your free beds on the PG Finder"); o.tap("button:has-text('PG Finder listing')", 2); o.scroll(520, 2); o.scroll(1100, 2); o.stop(.8)
    pub = ctx().new_page(); o2 = Rec.__new__(Rec); o2.p = pub; o2.who = "owner"; o2.cdp = pub.context.new_cdp_session(pub); o2.on = None; o2.cdp.on("Page.screencastFrame", o2._f)
    pub.goto(B + "/" + pg["slug"], wait_until="networkidle"); o2.wait(1.5); o2.start("Students see this page and send an enquiry"); o2.scroll(500, 2.2); o2.scroll(1100, 2.2); o2.stop(.8)
    o.p.evaluate("scrollTo(0,0)"); o.start("Call the student and fill the bed"); o.tap("button:has-text('Enquiries')", 2.4); o.stop(2)

    # headers and cards
    hp = b.new_context(viewport={"width": 1080, "height": 1920}, device_scale_factor=1).new_page()
    css = "@font-face{font-family:I;font-weight:100 900;src:url(data:font/woff2;base64," + base64.b64encode(FONT).decode() + ")}*{margin:0;box-sizing:border-box}body{font-family:I;letter-spacing:-.04em}"
    logo = lambda c: f'<svg viewBox="0 0 100 100" width="96" fill="{c}"><rect width="80" height="20" rx="3.6"/><rect x="80" width="20" height="80" rx="3.6"/><rect x="20" y="80" width="80" height="20" rx="3.6"/><rect y="20" width="20" height="80" rx="3.6"/></svg>'
    def img(html, h=1920):
        hp.set_content(f"<style>{css}</style>{html}"); hp.evaluate("document.fonts.ready"); hp.wait_for_timeout(120); return Image.open(io.BytesIO(hp.screenshot(clip={"x": 0, "y": 0, "width": 1080, "height": h}))).convert("RGB")
    def head(i, n, title): return img(f'<div style="width:1080px;height:216px;background:#7700F4;color:#fff;display:flex;align-items:center;gap:34px;padding:0 48px"><div style="flex:none;width:116px;height:116px;border-radius:50%;background:#fff;color:#7700F4;font-weight:800;font-size:64px;display:grid;place-items:center">{i}</div><div style="font-weight:800;font-size:54px;line-height:1.1;text-wrap:balance">{title}</div></div>', 216)
    def card(big, small): return img(f'<div style="width:1080px;height:1920px;background:#7700F4;color:#fff;display:flex;flex-direction:column;justify-content:center;padding:90px;gap:44px">{logo("#fff")}<div style="font-weight:800;font-size:118px;line-height:1">{big}</div><div style="font-weight:500;font-size:50px;line-height:1.3;letter-spacing:-.02em;color:#EADBFF">{small}</div></div>')
    cards = {"owner": (card("Run your PG from your phone", "Owner guide · sample PG, not real people"), card("Start here", "pg.lupfut.in/app<br>Tap “I’m the owner”")),
             "student": (card("Your PG, in one app", "Student guide · sample PG, not real people"), card("Start here", "Scan the QR in your PG,<br>or open pg.lupfut.in/app"))}
    heads = {w: [head(i + 1, len(c), x[0]) for i, x in enumerate(c)] for w, c in clips.items()}
    b.close()

for who, cl in clips.items():
    path = OUT / f"LupFut_{who}_guide.mp4"; c = av.open(str(path), "w"); v = c.add_stream("libx264", rate=30); v.width, v.height, v.pix_fmt = 1080, 1920, "yuv420p"; v.options = {"crf": "19", "preset": "medium", "movflags": "+faststart"}
    n = 0
    def put(im, k=1):
        global n
        for _ in range(k):
            for q in v.encode(av.VideoFrame.from_image(im)): c.mux(q)
            n += 1
    put(cards[who][0], 75); toc = []
    for (title, fr, end), hd in zip(cl, heads[who]):
        toc.append((round(n / 30, 1), title)); base = Image.new("RGB", (1080, 1920), "#F1ECF8"); base.paste(hd, (0, 0)); t0 = fr[0][0]; total = int((end - t0) * 30); j = 0; last = -1; cur = None
        for k in range(total):
            while j + 1 < len(fr) and fr[j + 1][0] <= t0 + k / 30: j += 1
            if j != last:
                im = Image.open(io.BytesIO(fr[j][1])).convert("RGB")
                if im.size != (780, 1688): im = im.resize((780, 1688), Image.LANCZOS)
                cur = base.copy(); cur.paste(im, (150, 224)); last = j
            put(cur)
    put(cards[who][1], 90)
    for q in v.encode(): c.mux(q)
    c.close(); print(path, round(n / 30, 1), "s", toc)
