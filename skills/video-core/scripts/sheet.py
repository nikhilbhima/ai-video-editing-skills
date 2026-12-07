#!/usr/bin/env python3
"""A contact sheet of a folder of stills, each labelled with its file name
(name stills by seconds, as product-film's stills.mjs does: t0007.40.jpg -> "7.40s"). One image shows
the whole cut: overlaps, empty frames, text that would not have time to read.

Usage:
  python3 sheet.py out/stills out/sheet.jpg            # 4 columns, 480 px tiles
  python3 sheet.py out/stills out/sheet.jpg 6 320

Needs: python3, Pillow.
"""
import argparse
import glob
import os
import re
import sys

try:
    from PIL import Image, ImageDraw
except ImportError:
    sys.exit("Pillow is missing. Ask the user, then: python3 -m pip install Pillow (or uv pip install Pillow).")


def label(name):
    m = re.match(r"^t([\d.]+)\.(?:jpg|jpeg|png)$", name)
    if m:
        return f"{float(m.group(1)):.2f}s"
    return os.path.splitext(name)[0]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir")
    ap.add_argument("out")
    ap.add_argument("cols", nargs="?", type=int, default=4)
    ap.add_argument("width", nargs="?", type=int, default=480, help="tile width in px")
    a = ap.parse_args()
    files = sorted(f for f in glob.glob(os.path.join(a.dir, "*")) if f.lower().endswith((".jpg", ".jpeg", ".png")))
    if not files:
        sys.exit(f"no stills in {a.dir}")
    first = Image.open(files[0])
    tw = a.width
    th = round(first.height * tw / first.width)
    rows = (len(files) + a.cols - 1) // a.cols
    sheet = Image.new("RGB", (tw * a.cols, th * rows), "#202020")
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(files):
        x, y = (i % a.cols) * tw, (i // a.cols) * th
        sheet.paste(Image.open(f).convert("RGB").resize((tw, th)), (x, y))
        t = label(os.path.basename(f))
        d.rectangle([x + 4, y + 4, x + 10 + 7 * len(t), y + 20], fill="#000000")
        d.text((x + 7, y + 6), t, fill="#ffe14d")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    sheet.save(a.out, quality=86)
    print(f"{a.out}: {len(files)} stills, {sheet.size[0]}x{sheet.size[1]}")


if __name__ == "__main__":
    main()
