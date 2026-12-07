"""Tanglish caption cards for test-01, timed to real speech bursts.

Text sources (fused): Hirthick's own burned-in captions in the old final (exact spellings),
ChatCut ASR (meaning, Tamil script), Whisper (good on hook + CTA). Words no source confirms are
left out, not guessed (one gap: the video count in mistake 1).
Timing: each piece's speech bursts (energy, pause >= 0.15 s) on the timeline; cards are spread
over speech time in proportion to their length, so they appear while the words are spoken.
Usage: python captions.py <cut_edit.json> <out_batch.json>
"""
import json
import re
import subprocess
import sys

FF = r"C:\Users\hirth\AppData\Local\Programs\ChatCut\ffmpeg.exe"
FPS = 30
WAV = "D:/HirthicksVision/footage/test-01-analysis/audio/video_20250825_{}.wav"
TAKE = {"b8bb15e5": "211728", "e40611a3": "212145", "8fa46e4f": "212311", "f1c6c22c": "212749",
        "b310912d": "212634", "937be89b": "212950"}

# One list per A-roll piece, in timeline order. "|" separates cards.
TEXT = [
    "Channel start panni | 90 days aachu. | But innum | 90 subscribers | kooda thodala.",
    "Athukana reasons-a pathi | intha video la soldran. | So naa panna thappa | neenga pannathinga.",
    "First reason, | lack of | consistency.",
    "So average-ah | 90 days | pathinganna, | naa ivlo varaikum | panni irukan.",
    "Second problem, | lack of | script writing.",
    "Enoda series, | athavuthu | Rant of 99%, | orey naal la | tha pannen. | But athu panrathuku | naa almost | two weeks...",
    "script | and re-shooting laye | waste-ah pochi.",
    "Last mistake. | Idhu thaan naa | pannathula romba | mokka-yana mistake.",
    "That is,",
    "Overhype in editing.",
    "Top creators oda | style-ah replicate | panren nu perla | sothapi olapi...",
    "Oru medium level la thaan | enoda video na | present pannen.",
    "Innum better-ah | panni irukalam nu | oru idea enaku | kadaisila than vanthuchi.",
    "Intha mistakes ellam | naa en content creation | process la pannitu irundhen. | Neenga oru creator-ah | start panreenganna, | please avoid pannunga. | Unga channel-ku | all the best!",
]


def bursts(wav, a, b):
    err = subprocess.run([FF, "-hide_banner", "-ss", str(a), "-t", str(b - a), "-i", wav, "-af",
                          "silencedetect=noise=-36dB:d=0.15", "-f", "null", "-"], capture_output=True, text=True).stderr
    s = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    e = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    sil = list(zip(s, e + [b - a] * (len(s) - len(e))))
    out, cur = [], 0.0
    for x, y in sil:
        if x - cur > 0.08:
            out.append((cur, x))
        cur = y
    if (b - a) - cur > 0.08:
        out.append((cur, b - a))
    return out or [(0.0, b - a)]


def main():
    cut = json.load(open(sys.argv[1]))
    edits = [{"action": "create_track", "ref": "cap", "sourceTrackId": None, "name": "Tanglish captions"}]
    for piece, text in zip(cut["adds"], TEXT):
        t0, n = piece["startFrame"], piece["durationFrames"]
        a = piece["sourceIn"] / 1e6
        br = bursts(WAV.format(TAKE[piece["assetId"][:8]]), a, a + n / FPS)
        cards = [c.strip() for c in text.split("|")]
        weights = [len(c) for c in cards]
        speech = sum(y - x for x, y in br)
        # map cumulative speech time -> timeline seconds
        def at(u):
            for x, y in br:
                if u <= y - x:
                    return x + u
                u -= y - x
            return br[-1][1]
        acc = 0.0
        for c, w in zip(cards, weights):
            s = at(acc * speech / sum(weights))
            acc += w
            e = at(acc * speech / sum(weights))
            sf = t0 + int(round(s * FPS))
            df = max(6, int(round(e * FPS)) - int(round(s * FPS)))
            df = min(df, t0 + n - sf)
            edits.append({"action": "create_card", "trackId": "$cap", "startFrame": sf, "durationFrames": df, "text": c})
    json.dump({"projectId": cut["projectId"], "action": "batch", "edits": edits}, open(sys.argv[2], "w"))
    print(len(edits) - 1, "cards")


if __name__ == "__main__":
    main()
