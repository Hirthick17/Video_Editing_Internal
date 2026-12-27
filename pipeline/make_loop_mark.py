"""Write the LupFut "Loop Block" mark (four bars locked into a square loop, pinwheel corners) as SVG + PNG.

    <venv python> pipeline/make_loop_mark.py [out_dir]      (default brand/lupfut/loop-mark)

Same geometry as Mark() in mg-library/promo/LoopMark.jsx: size L, bar thickness 0.2 L, corner radius 0.18 x thickness.
Outputs: loop_mark_white.svg / loop_mark_purple.svg, and transparent PNGs at 512, 256, 128 and 64 px.
The white PNG at 64 px is the on-video brand bug (placed ~36 px wide on a 1080-wide canvas).
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

L = 100.0
TH = L * 0.2
R = TH * 0.18
BARS = [(0, 0, L - TH, TH), (L - TH, 0, TH, L - TH), (TH, L - TH, L - TH, TH), (0, TH, TH, L - TH)]
COLORS = {"white": "#FFFFFF", "purple": "#7700F4"}


def svg(color: str) -> str:
    rects = "".join(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{R:g}"/>' for x, y, w, h in BARS)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {L:g} {L:g}" fill="{color}">{rects}</svg>\n'


def png(color: str, size: int) -> Image.Image:
    ss = 8                                     # supersample for clean edges
    big = Image.new("RGBA", (size * ss, size * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    k = size * ss / L
    for x, y, w, h in BARS:
        d.rounded_rectangle([x * k, y * k, (x + w) * k - 1, (y + h) * k - 1], radius=R * k, fill=color)
    return big.resize((size, size), Image.LANCZOS)


def main() -> int:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parents[1] / "brand" / "lupfut" / "loop-mark"))
    out.mkdir(parents=True, exist_ok=True)
    for name, c in COLORS.items():
        (out / f"loop_mark_{name}.svg").write_text(svg(c), encoding="utf-8")
        for s in (512, 256, 128, 64):
            png(c, s).save(out / f"loop_mark_{name}_{s}.png")
    print("wrote", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
