"""B-roll plan for test-01 → edit_item args. Frames are timeline frames (30 fps).
V2 = full-frame cutaways (picture only). V3 = green-screen overlays keyed with a chroma mask."""
import json, sys

P = "c0a829ec-72c5-4553-aff1-9fdecb0dd720"
TL = "946a1a6c-dc60-4aab-83c9-9297739f71fd"
A = {"screen": "aa678a3e3a", "wa_desk": "86256dd945", "wa_type": "4ebef3b136", "wa_keys": "31d38e48ba",
     "calendar": "d08c707d9c", "camera": "dadb9eec69", "tired": "fafa3f767c", "night": "9b15c72a66",
     "pen": "700457557f", "subscribe": "38791c603b"}

# (start, end, asset, source second, why)
V2 = [
    (80, 140, "screen", 16.0, "90 subscribers kooda thodala -> his real channel page"),
    (175, 230, "wa_desk", 0.5, "naa panna thappa -> him at the desk"),
    (410, 465, "screen", 8.0, "average 90 days la pathinganna -> YouTube search"),
    (500, 550, "wa_type", 1.0, "panni irukan -> typing"),
    (730, 790, "screen", 18.0, "Rant of 99% series -> his shorts list"),
    (850, 905, "pen", 3.0, "two weeks script -> writing"),
    (950, 1005, "night", 1.0, "script struggle -> late night"),
    (1070, 1125, "camera", 4.0, "re-shooting -> camera"),
    (1370, 1420, "wa_keys", 0.5, "top creators replicate -> editing keyboard"),
    (1440, 1488, "tired", 2.0, "sothapi olapi -> tired creator"),
    (1730, 1790, "camera", 10.0, "content creation process -> camera"),
    (1840, 1890, "wa_desk", 3.0, "if you're a creator -> desk"),
]


def chroma():
    return {"mode": "set", "enabled": True, "nodes": [{
        "id": "key", "kind": "chroma", "enabled": True, "invert": True, "operation": "union",
        "parameters": {"color": "#00FF00", "threshold": 0.35, "softness": 0.1, "spill": 0.5}}]}


V3 = [  # (start, end, asset, src, left, top, width, height, why)
    (20, 78, "calendar", 0.5, 140, 230, 800, 450, "90 days -> calendar flipping over his head"),
    (1888, 1958, "subscribe", 0.0, 0, 420, 1080, 608, "all the best for your channel -> subscribe click"),
]

adds = []
for s, e, a, src, why in V2:
    adds.append({"type": "video", "media": "video", "assetId": A[a], "trackId": "V2", "startFrame": s,
                 "durationFrames": e - s, "sourceIn": int(src * 1e6), "fit": "cover"})
for s, e, a, src, l, t, w, h, why in V3:
    adds.append({"type": "video", "media": "video", "assetId": A[a], "trackId": "V3", "startFrame": s,
                 "durationFrames": e - s, "sourceIn": int(src * 1e6), "left": l, "top": t, "width": w, "height": h,
                 "fadeInDurationFrames": 4, "fadeOutDurationFrames": 4, "mask": chroma()})
args = {"projectId": P, "timelineId": TL, "adds": adds}
if len(sys.argv) > 2 and sys.argv[2] == "validate":
    args["validateOnly"] = True
json.dump(args, open(sys.argv[1], "w"))
print(len(adds), "B-roll items")
