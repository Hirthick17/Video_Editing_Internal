"""Seed the LOCAL demo server (run_demo_server.ps1, port 4100) with obviously fake data for videos and sales demos.

All names are invented; phones are 9000xxxxxx test numbers; no Aadhaar/addresses. Idempotent-ish: re-run
on a fresh <MEDIA_ROOT>\\demo-db only. Owner credentials are written to demo-db\\demo.env.json (D:, not git).
Usage: python seed_demo.py [--month 2026-11]
"""
import json
import secrets
import sys
import urllib.request
from datetime import date, timedelta
from http.cookiejar import CookieJar
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "pipeline"))
from config import FFMPEG, MEDIA_ROOT  # noqa: E402

BASE = "http://localhost:4200"
ENVF = Path(str(MEDIA_ROOT / r"demo-db-guide\demo.env.json"))
cfg = json.loads(ENVF.read_text(encoding="utf-8-sig"))
jar = CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def call(method, path, body=None, headers=None):
    req = urllib.request.Request(BASE + path, method=method, headers={"Content-Type": "application/json", **(headers or {})},
                                 data=json.dumps(body).encode() if body is not None else None)
    try:
        with opener.open(req, timeout=30) as r:
            raw = r.read()
            return r.status, (json.loads(raw) if raw[:1] in (b"{", b"[") else raw)
    except urllib.error.HTTPError as e:
        return e.code, e.read()[:300]


def d(r):
    return r.get("data", r) if isinstance(r, dict) else r


# 1. Owner (admin API) + login; on re-run reuse the saved demo password
if cfg.get("OWNER_PASSWORD"):
    st, _ = call("POST", "/api/auth/login", {"phone": "9000011111", "password": cfg["OWNER_PASSWORD"]})
    assert st == 200, ("login", st)
else:
  st, o = call("POST", "/api/admin/owners", {"pgName": "Sample PG", "ownerName": "Senthil Kumar", "phone": "9000011111"},
             {"Authorization": f"Bearer {cfg['ADMIN_TOKEN']}"})
  assert st in (200, 201), (st, o)
  pw = d(o).get("password")
  st, _ = call("POST", "/api/auth/login", {"phone": "9000011111", "password": pw})
  assert st == 200, ("login", st)
  new_pw = "demo-" + secrets.token_urlsafe(12)
  st, r = call("POST", "/api/me/password", {"currentPassword": pw, "newPassword": new_pw})
  if st != 200:  # schema may differ; keep the one-time password then
      new_pw = pw
  cfg.update({"OWNER_PHONE": "9000011111", "OWNER_PASSWORD": new_pw})
  ENVF.write_text(json.dumps(cfg, indent=1), encoding="utf-8")
  call("POST", "/api/auth/login", {"phone": "9000011111", "password": new_pw})

# 2. Property: 2 floors, 8 rooms
def items(path):
    st, r = call("GET", path)
    r = d(r)
    return r if isinstance(r, list) else (r.get("items") or r.get("rooms") or r.get("floors") or r.get("tenants") or [])


have_floors = {f.get("name"): f.get("id") for f in items("/api/floors")}
floors = {n: have_floors.get(n) or d(call("POST", "/api/floors", {"name": n})[1])["id"] for n in ("Ground floor", "First floor")}
have_rooms = {str(r.get("number")): r.get("id") for r in items("/api/rooms")}
rooms = []
for num, fl, typ, cap, rent in [("101", "Ground floor", "non_ac", 3, 6500), ("102", "Ground floor", "non_ac", 3, 6500),
                                ("103", "Ground floor", "ac", 2, 8500), ("104", "Ground floor", "ac", 2, 8500),
                                ("201", "First floor", "non_ac", 3, 6000), ("202", "First floor", "non_ac", 3, 6000),
                                ("203", "First floor", "ac", 2, 8000), ("204", "First floor", "ac", 3, 7500)]:
    if num in have_rooms:
        rooms.append((have_rooms[num], cap))
        continue
    st, r = call("POST", "/api/rooms", {"number": num, "floorId": floors[fl], "roomType": typ, "capacity": cap,
                                        "rentPerBed": rent, "ebMeter": f"M-{num}"})
    assert st in (200, 201), (num, st, r)
    rooms.append((d(r)["id"], cap))

# 3. Tenants: 18 of 21 beds filled → 3 free beds (rooms 202, 204 partly empty)
names = ["Arjun K", "Karthik R", "Vignesh S", "Pradeep M", "Rahul T", "Suresh P", "Dinesh V", "Manoj B", "Hari N",
         "Ajay L", "Naveen D", "Sanjay G", "Rohit A", "Deepak C", "Ashwin J", "Kiran E", "Gokul H", "Varun S"]
plan = [3, 3, 2, 2, 3, 1, 2, 2]  # beds filled per room (capacities 3,3,2,2,3,3,2,3 = 21)
have_t = {t.get("fullName"): t.get("id") for t in items("/api/tenants")}
tenants, i = [], 0
for (rid, cap), n in zip(rooms, plan):
    for _ in range(n):
        if names[i] in have_t:
            tenants.append(have_t[names[i]])
            i += 1
            continue
        st, r = call("POST", "/api/tenants", {"fullName": names[i], "roomId": rid, "mobile": f"90000201{i:02d}",
                                              "joinedOn": "2026-09-01"})
        assert st in (200, 201), (names[i], st, r)
        tenants.append(d(r)["id"])
        i += 1

# 4. Today: 2 out of station, 3 skipping dinner
today = date.today()
for t in tenants[:2]:
    call("POST", "/api/attendance/absences", {"tenantId": t, "startsAt": f"{today}T08:00:00+05:30",
                                              "endsAt": f"{today + timedelta(days=2)}T20:00:00+05:30", "reason": "Going home"})
for t in tenants[5:8]:
    call("POST", "/api/attendance/meal-skips", {"tenantId": t, "day": str(today), "meals": ["D"]})

# 4b. Public PG Finder listing (so the student booking page shows live free beds)
st, r = call("PUT", "/api/listing", {"slug": "sample-pg", "published": True, "area": "Near VIT Chennai",
                                     "address": "Kelambakkam, Chennai", "gender": "boys", "food": "both", "distanceKm": 1.2,
                                     "amenities": ["wifi", "ac", "hot_water", "washing_machine", "power_backup", "cctv"],
                                     "description": "Home-style food, clean rooms, 5 minutes from campus."})
print("listing", st, (r if st != 200 else ""))

# 5. Last month's invoices
month = sys.argv[sys.argv.index("--month") + 1] if "--month" in sys.argv else "2026-11"
prev_m = f"{int(month[:4])}-{int(month[5:]) - 1:02d}"
print("eb", call("POST", f"/api/billing/eb/{month}/readings", {"readings": [{"room": str(n), "prev": 1200 + k * 90, "curr": 1200 + k * 90 + u} for k, (n, u) in enumerate(
    [(101, 96), (102, 88), (103, 164), (104, 172), (201, 92), (202, 40), (203, 158), (204, 131)])]})[0])
print("eb confirm", call("POST", f"/api/billing/eb/{month}/confirm", {"choices": {}}))
st, r = call("POST", f"/api/billing/invoices/{month}/generate")
print("invoices", month, st)
print(f"seeded: {len(rooms)} rooms, {len(tenants)} tenants, {sum(c for _, c in rooms) - len(tenants)} free beds")
