#!/usr/bin/env python3
"""Paper pieces for a cut-out collage: a cut-out photo on a paper border with a torn or
scissor-cut edge, torn paper strips for labels, and a paper ground. numpy + Pillow only,
seeded, so the same command always makes the same file.

  python3 paper.py cut  bike.png  out/bike-paper.png --border 1.1% --edge cut --tone mono
  python3 paper.py cut  photo.jpg out/photo-torn.png --border 0 --edge torn       (a torn photo)
  python3 paper.py cut  photo.jpg out/photo-print.png --border 3% --edge clean    (a print with a white margin)
  python3 paper.py cut  frame.jpg out/subject.png --mask mask.png --tone sepia    (photo + a separate mask)
  python3 paper.py strip out/label.png --size 900x160 --color "#F3EDE0" --sides lr
  python3 paper.py ground out/ground.png --size 1920x1080 --color "#EFE8DA" --grid dots

cut: the input is an RGBA cut-out (from objcut.swift or rembg) or any photo. With no alpha and
no --mask the whole rectangle is the piece. The piece gets:
  --border   paper margin around the subject: px, or % of the longer side (default 1.1%)
  --edge     clean (smooth sticker edge), cut (hand-cut with scissors: slow wobble, crisp),
             torn (fibrous: fast wobble and a white paper core along the edge)
  --tone     keep, mono (grey, blacks lifted to warm ink), sepia, print (keep colour, a little
             less saturated, blacks lifted): archive photos read as one set when they share a tone
  --paper    the border colour (default #F7F3EA, a warm white)
  --tear     how far the edge wanders, in px (default: 0.55x the border for torn, 0.28x for
             cut, at least 6 px and 1.5 px at 1000 px, scaled with the piece)
  --outline  optional thin line on the outer edge, "#hex" or "#hex:px" (default off)
  --grain    paper fibre strength 0 to 0.2 (default 0.06); the photo gets 60% of it
  --width    resize the input to this width first, so --border px are the final px
  --shadow   bake a two-layer shadow (contact + cast) into the PNG; leave it off when an
             engine draws the shadow, so the piece can lift and its shadow can move
strip: a paper strip or card with torn (--edge torn) or cut sides; --sides picks which of
       l, r, t, b are torn (the rest are straight cuts). Text goes on it in the engine.
ground: a paper ground plate with fibre grain, faint blotches and an optional dot or square grid.

Every command prints one JSON line: the file, its size, and for cut the position of the input's
top-left corner inside the output (offset), so the engine can line the piece up with its source.

Needs: python3 with numpy and Pillow. No engine and no Remotion licence: it only writes PNGs.
"""
import argparse
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageOps


# ---------- small numeric helpers (float32 throughout)

def hex_rgb(s):
    s = s.strip().lstrip("#")
    if len(s) != 6:
        sys.exit(f"colour must be #rrggbb, got {s!r}")
    return np.array([int(s[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], dtype=np.float32)


def box(a, r, axis):
    """Box blur of radius r along one axis, by cumulative sums (edge values repeat)."""
    if r < 1:
        return a
    pad = [(0, 0)] * a.ndim
    pad[axis] = (r + 1, r)
    c = np.cumsum(np.pad(a, pad, mode="edge"), axis=axis, dtype=np.float64)
    n = a.shape[axis]
    hi = [slice(None)] * a.ndim
    lo = [slice(None)] * a.ndim
    hi[axis] = slice(2 * r + 1, 2 * r + 1 + n)
    lo[axis] = slice(0, n)
    return ((c[tuple(hi)] - c[tuple(lo)]) / (2 * r + 1)).astype(np.float32)


def blur(a, sigma):
    """Three box passes: close to a Gaussian of this sigma, in float."""
    if sigma <= 0.3:
        return a
    w = math.sqrt(12 * sigma * sigma / 3 + 1)
    r = max(1, int(round((w - 1) / 2)))
    for _ in range(3):
        a = box(box(a, r, 0), r, 1)
    return a


def value_noise(h, w, py, px, rng):
    """Smooth noise in -1..1 with a feature size of about py by px pixels."""
    gh, gw = h // max(1, py) + 3, w // max(1, px) + 3
    g = rng.random((gh, gw), dtype=np.float32) * 2 - 1
    big = Image.fromarray(g).resize((gw * max(1, px), gh * max(1, py)), Image.BICUBIC)
    oy, ox = int(rng.integers(0, max(1, py))), int(rng.integers(0, max(1, px)))
    return np.asarray(big, dtype=np.float32)[oy:oy + h, ox:ox + w]


def fbm(h, w, periods, rng, weights=None):
    """A sum of noise octaves, scaled to about -1..1."""
    weights = weights or [1.0] * len(periods)
    out = np.zeros((h, w), np.float32)
    for p, k in zip(periods, weights):
        py, px = p if isinstance(p, tuple) else (p, p)
        out += k * value_noise(h, w, py, px, rng)
    return out / max(1e-6, float(np.abs(out).max()))


def fibre(h, w, rng):
    """Paper texture in about 0..1: fine tooth plus short fibres running both ways."""
    tooth = fbm(h, w, [2, 4, 9], rng, [0.5, 0.35, 0.25])
    fib = fbm(h, w, [(2, 22), (22, 2), (3, 40)], rng, [0.45, 0.45, 0.25])
    t = 0.65 * tooth + 0.35 * fib
    return np.clip(0.5 + 0.5 * t, 0, 1)


def signed_px(field, level):
    """Approximate signed distance in px to the field's level set (positive inside)."""
    gy, gx = np.gradient(field)
    g = np.sqrt(gx * gx + gy * gy)
    return (field - level) / np.maximum(g, 1e-6)


EDGES = {
    # name: (noise periods px, weights, amplitude as a share of the border, minimum amplitude px)
    "clean": ([], [], 0.0, 0.0),
    "cut": ([90, 35], [1.0, 0.35], 0.28, 1.5),
    "torn": ([60, 18, 6, 2.5], [1.0, 0.55, 0.35, 0.18], 0.55, 6.0),
}


def edge_amp(mode, border, scale, tear):
    periods, _, share, floor = EDGES[mode]
    if not periods:
        return 0.0
    return tear if tear > 0 else max(floor * scale, share * border)


def edge_alpha(d, mode, amp, rng, scale):
    """Turn a signed distance into an anti-aliased alpha, with the edge's wobble added."""
    periods, weights, _, _ = EDGES[mode]
    rim = np.zeros_like(d)
    if periods and amp > 0:
        h, w = d.shape
        ps = [max(1, int(round(p * scale))) for p in periods]
        n = fbm(h, w, ps, rng, weights)
        n = np.clip(n / max(1e-6, 2.0 * float(n.std())), -1.25, 1.25)   # +-1 is two sigma
        d = d + amp * n
        if mode == "torn":
            # the torn fibre core: a pale band 2.5 to 5.5 px inside the edge, wider where the tear bites
            core = (2.5 + 3.0 * np.clip(n, 0, 1)) * scale
            rim = np.clip(1.0 - d / core, 0, 1) * (d > -0.5)
    return np.clip(d + 0.5, 0, 1), rim


def load_piece(path, mask_path, width):
    im = Image.open(path)
    im = ImageOps.exif_transpose(im)
    if width and im.width != width:
        im = im.resize((width, max(1, round(im.height * width / im.width))), Image.LANCZOS)
    rgba = np.asarray(im.convert("RGBA"), dtype=np.float32) / 255.0
    rgb, a = rgba[..., :3], rgba[..., 3]
    if mask_path:
        m = Image.open(mask_path).convert("L").resize((im.width, im.height), Image.LANCZOS)
        a = np.asarray(m, dtype=np.float32) / 255.0
    return rgb, a


def tone(rgb, mode, ink, paper, alpha):
    if mode == "keep":
        return rgb
    lum = rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    seen = lum[alpha > 0.5] if (alpha > 0.5).any() else lum.ravel()   # levels from the subject only
    lo, hi = np.percentile(seen, 1), np.percentile(seen, 99.5)
    lum = np.clip((lum - lo) / max(1e-3, hi - lo), 0, 1)
    if mode == "mono":
        return ink + (paper - ink) * lum[..., None]
    if mode == "sepia":
        dark, light = hex_rgb("#2A1E14"), hex_rgb("#F1E3C8")
        return dark + (light - dark) * (lum[..., None] ** 0.95)
    if mode == "print":
        grey = lum[..., None]
        sat = grey + 0.82 * (rgb - grey)
        return ink + (paper - ink) * np.clip(sat, 0, 1)
    sys.exit(f"unknown --tone {mode!r}")


def shadow_layer(alpha, scale):
    """Contact shadow (tight, darker) plus a cast shadow down and to the right."""
    def shifted(a, dx, dy):
        out = np.zeros_like(a)
        h, w = a.shape
        dx, dy = int(round(dx)), int(round(dy))
        out[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = \
            a[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]
        return out
    contact = blur(shifted(alpha, 1.5 * scale, 2.5 * scale), 2.0 * scale) * 0.35
    cast = blur(shifted(alpha, 8 * scale, 14 * scale), 14 * scale) * 0.28
    return np.clip(contact + cast - contact * cast, 0, 1)


def parse_border(s, w, h):
    s = str(s).strip()
    if s.endswith("%"):
        return float(s[:-1]) / 100.0 * max(w, h)
    return float(s)


def save(path, arr):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    Image.fromarray(np.clip(arr * 255 + 0.5, 0, 255).astype(np.uint8)).save(path)


# ---------- commands

def cmd_cut(a):
    rng = np.random.default_rng(a.seed)
    rgb, alpha = load_piece(a.input, a.mask, a.width)
    h, w = alpha.shape
    border = max(0.0, parse_border(a.border, w, h))
    scale = max(0.5, max(w, h) / 1000.0)          # noise and shadow sizes follow the piece's size
    amp = edge_amp(a.edge, max(border, 2 * scale), scale, a.tear)
    pad = int(math.ceil(border + 1.3 * amp + 4 * scale + (40 * scale if a.shadow else 0)))
    H, W = h + 2 * pad, w + 2 * pad
    A = np.zeros((H, W), np.float32)
    A[pad:pad + h, pad:pad + w] = alpha
    C = np.zeros((H, W, 3), np.float32)
    ink, paper = hex_rgb(a.ink), hex_rgb(a.paper)
    C[pad:pad + h, pad:pad + w] = tone(rgb, a.tone, ink, paper, alpha)

    # the outline: blur the mask and cut it at the level that sits `border` px outside a straight
    # edge (for a Gaussian, level = Phi(-border / sigma)); sigma is wide enough that the signed
    # distance stays valid across the whole wobble, then the wobble goes on top of that distance
    sigma = max(0.8 * scale, (border + amp) / 2.5 if border >= 1 else amp / 1.5)
    level = 0.5 * (1 + math.erf(-border / (sigma * math.sqrt(2)))) if border >= 1 else 0.5
    d = signed_px(blur(A, sigma), level)
    shape, rim = edge_alpha(d, a.edge, amp, rng, scale)

    tex = fibre(H, W, rng)
    shade = 1.0 - a.grain * (tex - 0.5) * 2.0
    border_rgb = paper[None, None, :] * shade[..., None]
    photo_rgb = C * (1.0 - 0.6 * a.grain * (tex - 0.5) * 2.0)[..., None]
    out = border_rgb * (1 - A[..., None]) + photo_rgb * A[..., None]
    if a.edge == "torn":
        core = np.clip(paper * 1.04 + 0.02, 0, 1)
        out = out + (core - out) * (0.85 * rim)[..., None]
    if a.outline:
        col, _, px = a.outline.partition(":")
        width = float(px or 1.5) * scale
        line = np.clip(1.0 - np.abs(d_outer(shape) - width / 2) / (width / 2 + 0.5), 0, 1)
        out = out + (hex_rgb(col) - out) * (0.85 * line)[..., None]

    rgba = np.dstack([np.clip(out, 0, 1), shape])
    if a.shadow:
        sh = shadow_layer(shape, scale)
        sc = hex_rgb("#2B2118")
        top = shape[..., None]
        col = rgba[..., :3] * top + sc * sh[..., None] * (1 - top)
        al = shape + sh * (1 - shape)
        rgba = np.dstack([col / np.maximum(al[..., None], 1e-6), al])

    ys, xs = np.nonzero(rgba[..., 3] > 0.004)
    if len(ys) == 0:
        sys.exit("the piece came out empty: check the mask or the input's alpha")
    y0, y1 = max(0, ys.min() - 2), min(H, ys.max() + 3)
    x0, x1 = max(0, xs.min() - 2), min(W, xs.max() + 3)
    rgba = rgba[y0:y1, x0:x1]
    save(a.output, rgba)
    print(json.dumps({"file": a.output, "width": int(x1 - x0), "height": int(y1 - y0),
                      "offset": [int(pad - x0), int(pad - y0)], "border_px": round(border, 1),
                      "edge": a.edge, "tone": a.tone, "shadow": bool(a.shadow), "seed": a.seed}))


def d_outer(shape):
    """Distance in px inward from the piece's outer edge, for the optional outline."""
    return signed_px(blur(shape, 0.7), 0.5)


def parse_size(s):
    try:
        w, h = (int(v) for v in s.lower().split("x"))
        return w, h
    except ValueError:
        sys.exit(f"--size must be WxH, got {s!r}")


def cmd_strip(a):
    rng = np.random.default_rng(a.seed)
    w, h = parse_size(a.size)
    scale = max(0.5, min(w, h) / 160.0)
    amp = (4.0 if a.edge == "torn" else 1.5) * scale
    m = int(math.ceil(amp * 3 + 4))
    H, W = h + 2 * m, w + 2 * m
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # distance inside each side; torn sides get a 1-D wobble along their length
    def wob(n, periods, k):
        out = np.zeros(n, np.float32)
        for p, wt in zip(periods, [1.0, 0.5, 0.3, 0.15]):
            pts = rng.random(n // max(1, int(p)) + 3) * 2 - 1
            out += wt * np.interp(np.arange(n) / max(1, p), np.arange(len(pts)), pts).astype(np.float32)
        return k * out / max(1e-6, float(np.abs(out).max()))
    torn_p = [40 * scale, 12 * scale, 4 * scale, 1.8 * scale]
    cut_p = [120 * scale, 50 * scale]
    sides = set(a.sides)
    def side_wobble(n, s):
        return wob(n, torn_p if (a.edge == "torn" and s in sides) else cut_p,
                   amp if (a.edge == "torn" and s in sides) else 0.6 * scale)
    dl = xx - m - side_wobble(H, "l")[:, None]
    dr = (m + w) - xx - side_wobble(H, "r")[:, None]
    dt = yy - m - side_wobble(W, "t")[None, :]
    db = (m + h) - yy - side_wobble(W, "b")[None, :]
    d = np.minimum(np.minimum(dl, dr), np.minimum(dt, db))
    shape = np.clip(d + 0.5, 0, 1)
    tex = fibre(H, W, rng)
    col = hex_rgb(a.color)[None, None, :] * (1.0 - a.grain * (tex - 0.5) * 2.0)[..., None]
    if a.edge == "torn":
        torn_d = np.full_like(d, 1e9)
        for s, ds in (("l", dl), ("r", dr), ("t", dt), ("b", db)):
            if s in sides:
                torn_d = np.minimum(torn_d, ds)
        rim = np.clip(1.0 - torn_d / (3.0 * scale), 0, 1) * (torn_d > -0.5)
        core = np.clip(hex_rgb(a.color) * 1.06 + 0.04, 0, 1)
        col = col + (core - col) * (0.8 * rim)[..., None]
    save(a.output, np.dstack([np.clip(col, 0, 1), shape]))
    print(json.dumps({"file": a.output, "width": W, "height": H, "margin": m, "sides": a.sides,
                      "edge": a.edge, "seed": a.seed}))


def cmd_ground(a):
    rng = np.random.default_rng(a.seed)
    w, h = parse_size(a.size)
    s = max(w, h) / 1920.0
    base = hex_rgb(a.color)
    tex = fibre(h, w, rng)
    blot = fbm(h, w, [int(420 * s), int(160 * s)], rng, [1.0, 0.5])
    lum = 1.0 - a.grain * (tex - 0.5) * 2.0 + 0.025 * blot
    img = base[None, None, :] * lum[..., None]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    if a.grid != "none":
        step = a.step * s
        ink = hex_rgb(a.ink)
        if a.grid == "dots":
            dx = (xx % step) - step / 2
            dy = (yy % step) - step / 2
            r = 1.6 * s
            mark = np.clip(r - np.sqrt(dx * dx + dy * dy) + 0.5, 0, 1) * 0.16
        else:
            lw = max(1.0, 1.0 * s)
            gx = np.minimum(xx % step, step - xx % step)
            gy = np.minimum(yy % step, step - yy % step)
            mark = np.clip(lw - np.minimum(gx, gy) + 0.5, 0, 1) * 0.07
        img = img + (ink - img) * mark[..., None]
    # a faint vignette, 6% at the corners
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / math.sqrt(2)
    img = img * (1.0 - 0.06 * np.clip(r, 0, 1) ** 2)[..., None]
    save(a.output, np.clip(img, 0, 1))
    print(json.dumps({"file": a.output, "width": w, "height": h, "grid": a.grid, "seed": a.seed}))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("cut", help="a cut-out on a paper border")
    c.add_argument("input")
    c.add_argument("output")
    c.add_argument("--mask", default="")
    c.add_argument("--border", default="1.1%")
    c.add_argument("--edge", choices=list(EDGES), default="cut")
    c.add_argument("--tone", choices=["keep", "mono", "sepia", "print"], default="keep")
    c.add_argument("--paper", default="#F7F3EA")
    c.add_argument("--ink", default="#1E1A16", help="the darkest tone for mono and print")
    c.add_argument("--outline", default="")
    c.add_argument("--grain", type=float, default=0.06)
    c.add_argument("--tear", type=float, default=0, help="edge wobble in px (default: from the border)")
    c.add_argument("--width", type=int, default=0)
    c.add_argument("--shadow", action="store_true")
    c.add_argument("--seed", type=int, default=1)
    s = sub.add_parser("strip", help="a torn or cut paper strip")
    s.add_argument("output")
    s.add_argument("--size", default="900x160")
    s.add_argument("--color", default="#F3EDE0")
    s.add_argument("--sides", default="lr", help="torn sides, any of l r t b")
    s.add_argument("--edge", choices=["torn", "cut"], default="torn")
    s.add_argument("--grain", type=float, default=0.07)
    s.add_argument("--seed", type=int, default=1)
    g = sub.add_parser("ground", help="a paper ground plate")
    g.add_argument("output")
    g.add_argument("--size", default="1920x1080")
    g.add_argument("--color", default="#EFE8DA")
    g.add_argument("--grid", choices=["none", "dots", "squares"], default="none")
    g.add_argument("--step", type=float, default=36, help="grid pitch in px at 1920 wide")
    g.add_argument("--ink", default="#1E1A16")
    g.add_argument("--grain", type=float, default=0.05)
    g.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    {"cut": cmd_cut, "strip": cmd_strip, "ground": cmd_ground}[a.cmd](a)


if __name__ == "__main__":
    main()
