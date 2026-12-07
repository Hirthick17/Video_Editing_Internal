"""Event-bound SFX for test-01 (every sound has a visual event; playbook §4)."""
import json, sys

P = "c0a829ec-72c5-4553-aff1-9fdecb0dd720"
EV = [  # (frame, library id, dB, event)
    (0, "definitive-punch-impact", -6, "hook open"),
    (40, "explosive-flash-impact", -8, "counter 90 DAYS"),
    (92, "definitive-punch-impact", -8, "counter 90 SUBSCRIBERS"),
    (140, "airy-short-whoosh", -12, "cut to channel page"),
    (175, "micro-whip-pan", -12, "cut to desk"),
    (300, "deep-arrival-boom", -6, "MISTAKE 1 title"),
    (410, "airy-short-whoosh", -12, "cutaway"),
    (600, "deep-arrival-boom", -6, "MISTAKE 2 title"),
    (730, "airy-short-whoosh", -12, "cut to Rant of 99% list"),
    (850, "breezy-whip-whoosh", -12, "cut to writing"),
    (1070, "micro-whip-pan", -12, "cut to camera"),
    (1100, "record-scratch-stop", -8, "waste-ah pochi"),
    (1255, "explosive-flash-impact", -6, "MISTAKE 3 title"),
    (1370, "airy-short-whoosh", -12, "cut to keyboard"),
    (1440, "micro-whip-pan", -12, "cut to tired creator"),
    (1674, "bright-sparkle-whoosh", -10, "CTA start"),
    (1940, "correct-answer-ding", -8, "end"),
]
# Library sounds have unknown lengths (0.6 s to 3.5 s): keep natural length, round-robin over 4 tracks
# so same-track events are >= 5.8 s apart (no collisions).
adds = [{"type": "audio", "assetId": f"library:sound:{i}", "trackId": f"A{2 + k % 4}", "startFrame": f,
         "decibelAdjustment": db} for k, (f, i, db, _) in enumerate(EV)]
json.dump({"projectId": P, "adds": adds}, open(sys.argv[1], "w"))
print(len(adds), "SFX")
