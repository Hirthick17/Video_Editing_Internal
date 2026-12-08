"""Make a QR code PNG for a video end card, and prove it scans by decoding it again.

Usage: <venv python> pipeline/make_qr.py <url> <out.png> [--color #2A0057]
Dark modules on white (the polarity every phone camera reads), high error correction, 4-module quiet zone.
Fails loudly if the decoded text differs from the URL.
"""
import argparse
import sys

import qrcode
from qrcode.constants import ERROR_CORRECT_H

ap = argparse.ArgumentParser()
ap.add_argument("url"); ap.add_argument("out"); ap.add_argument("--color", default="#2A0057")
a = ap.parse_args()
q = qrcode.QRCode(error_correction=ERROR_CORRECT_H, box_size=24, border=4)
q.add_data(a.url); q.make(fit=True)
img = q.make_image(fill_color=a.color, back_color="white").convert("RGB")
img.save(a.out)
try:
    import cv2
    got, _, _ = cv2.QRCodeDetector().detectAndDecode(cv2.imread(a.out))
except ImportError:
    sys.exit("opencv not installed: cannot prove the QR scans")
if got != a.url:
    sys.exit(f"QR decodes to {got!r}, expected {a.url!r}")
print(a.out, img.size, "decodes to", got)
