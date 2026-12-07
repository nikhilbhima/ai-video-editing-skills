"""Turn a cut-out person into brand-colored halftone dots on transparency (numpy + PIL only).

    python3 halftone.py seg/ ht/ --size 1080,1350 --cell 12 --colors 1A1410,7A3B1E,E0874A,F6E7D8
    python3 halftone.py seg/ ht/ --still 40        # one frame, to tune --cell and --gamma first

`seg/` holds `f/00001.jpg...` (frames) and `m/00001.png...` (masks from cutout.swift). Each cell's
mean brightness under the mask sets its dot size (bright = big) and its color along `--colors`
(dark to light). Dark cells stay empty, but inside the figure they keep a pin dot so the
silhouette still reads; dots fade where the mask fades. Frames come out as RGBA PNGs; wrap them
with: ffmpeg -framerate 30 -i ht/%05d.png -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le ht.mov

Use it where footage is too soft to show plainly (a wide shot cropped to vertical): the dots turn
the softness into a style. For a two-color dither of the whole frame, use dither.py instead.
"""
import argparse
import os

import numpy as np
from PIL import Image, ImageFilter, ImageOps

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("seg")
ap.add_argument("out")
ap.add_argument("--crop", default="", help="x,y,w,h crop of the source frames before sizing")
ap.add_argument("--size", default="1080,1350", help="output W,H (the crop is resized to it)")
ap.add_argument("--cell", type=int, default=12, help="dot pitch in px (10 to 16 reads on a phone)")
ap.add_argument("--gamma", type=float, default=1.35)
ap.add_argument("--colors", default="111111,4A4A4A,A0A0A0,F4F4F4", help="hex stops, dark to light")
ap.add_argument("--still", type=int, default=0, help="only this frame number")
ap.add_argument("--first", type=int, default=1)
ap.add_argument("--last", type=int, default=99999)
a = ap.parse_args()
W, H = (int(v) for v in a.size.split(","))
cell = a.cell
os.makedirs(a.out, exist_ok=True)

stops = np.array([[int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)] for h in a.colors.split(",")])
pos = np.linspace(0, 1, len(stops))


def ramp(v):
    out = np.zeros(v.shape + (3,))
    for c in range(3):
        out[..., c] = np.interp(v, pos, stops[:, c])
    return out


yy, xx = np.mgrid[0:H, 0:W]
cy = (yy % cell) - cell / 2 + 0.5
cx = (xx % cell) - cell / 2 + 0.5
dist = np.sqrt(cx * cx + cy * cy)
gy, gx = H // cell + 1, W // cell + 1

files = sorted(f for f in os.listdir(os.path.join(a.seg, "f")) if f.endswith(".jpg"))
for f in files:
    n = int(f.split(".")[0])
    if (a.still and n != a.still) or n < a.first or n > a.last:
        continue
    col = Image.open(os.path.join(a.seg, "f", f)).convert("L")
    msk = Image.open(os.path.join(a.seg, "m", f.replace(".jpg", ".png"))).convert("L")
    if a.crop:
        x, y, w, h = (int(v) for v in a.crop.split(","))
        col, msk = col.crop((x, y, x + w, y + h)), msk.crop((x, y, x + w, y + h))
    # features first: equalize and sharpen so eyes, brows and hair survive as dots
    col = ImageOps.autocontrast(col, cutoff=1)
    col = col.filter(ImageFilter.UnsharpMask(radius=max(2, cell // 3), percent=220, threshold=2))
    L = np.asarray(col.resize((gx, gy), Image.BOX), dtype=np.float32) / 255.0
    M = np.asarray(msk.resize((gx, gy), Image.BOX), dtype=np.float32) / 255.0
    # stretch the figure's own range, so a dark suit still reads
    inside = M > 0.5
    if inside.any():
        lo, hi = np.percentile(L[inside], 3), np.percentile(L[inside], 99)
        L = np.clip((L - lo) / max(hi - lo, 1e-3), 0, 1)
    # add back detail against the neighbourhood, so a face is not one flat tone
    Lb = np.asarray(Image.fromarray((L * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), dtype=np.float32) / 255.0
    L = np.clip(L + 1.1 * (L - Lb), 0, 1) ** a.gamma
    Lc = np.repeat(np.repeat(L, cell, 0), cell, 1)[:H, :W]
    Mc = np.repeat(np.repeat(M, cell, 0), cell, 1)[:H, :W]
    r = np.maximum(np.sqrt(np.clip((Lc - 0.06) / 0.94, 0, 1)) * cell * 0.60, 0.13 * cell * (Mc > 0.5))
    alpha = np.clip(r - dist + 0.5, 0, 1) * np.clip((Mc - 0.15) / 0.6, 0, 1)
    img = np.dstack([ramp(0.15 + 0.85 * Lc) * 255, alpha * 255]).astype(np.uint8)
    Image.fromarray(img, "RGBA").save(os.path.join(a.out, f"{n:05d}.png"), compress_level=1)
print("done", a.out)
