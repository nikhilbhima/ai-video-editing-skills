#!/usr/bin/env python3
"""Line up found images for a shape-locked match cut: every circle (a wheel, a clock, the moon, an
eclipse, an iris) moved and scaled so it sits at the frame's centre at one radius, so a hard cut keeps
the circle and changes the world around it (references/lining-up.md).

Two ways to find the circle:
  photo modes (auto, threshold, eclipse, iris, manual): OpenCV finds the circle in the photo (a
    threshold against a plain museum backdrop, else HoughCircles, then a snap to the sharpest rim) and
    the photo keeps its own world around it. Pixels outside the photo are only invented on a plain
    backdrop; anything else fails as "overflow" rather than show a smeared edge.
  cutout: Apple Vision cuts the object out (objcut.swift from the video-core skill, macOS 14+) and it
    lands on a plain ground (black by default), scaled by the cut-out's area. Use it for objects that
    are not perfect circles (hand-made wheels, struck medals, a plate that fills its whole photo): they
    all sit at the same size, and nothing around them flickers from shot to shot.

ITEMS.json is a list; only "src" is required:
  [{"src": "sources/cma/cma_100001.jpg", "name": "1890-cart-wheel"},
   {"src": "sources/cma/cma_100002.jpg", "split": "L", "mode": "cutout"},     # one face of a two-sided photo
   {"src": "sources/nasa/eclipse.jpg", "mode": "eclipse"},
   {"src": "sources/wiki/eye.jpg", "mode": "iris", "hint": [0.52, 0.47, 0.18]},
   {"src": "sources/met/plate.jpg", "crop": [0, 0, 1, 0.9], "refine": true}]
  split   "L" or "R": take that half (museum photos of medals and coins often show both faces side by side)
  crop    [x0, y0, x1, y1] as fractions: drop rulers, colour bars, labels
  hint    [cx, cy, r] as fractions of the width (cx, r) and height (cy): a rough circle to search near
          (needed for iris and manual)
  refine  snap to the strongest rim nearby (sharp metal edges beat soft drop shadows)
  thr     threshold for the backdrop mask (0-255) when auto picks the wrong edge
Any other keys (a year, a credit) are carried into the report.
Or pass image files / a folder instead of ITEMS.json, with --mode for all of them.

Usage (OpenCV is only needed here, so run it through uv):
  uv run --with opencv-python-headless --with numpy --with pillow python3 shapelock.py items.json aligned/
  uv run ... shapelock.py "sources/cma/*.jpg" aligned/ --mode cutout --ground "#0a0806"
  options: --size 1080  --radius 324 (30% of the width)  --wide 1536 (a copy big enough to spin
           without corners showing; 0 = off)  --max-up 1.6 (refuse to enlarge more: it goes soft)
Writes aligned/<name>.jpg, aligned/wide/<name>.jpg, aligned/shapelock.json (status, method, radius,
scale, sharpness per item) and aligned/_sheet.jpg (every result, labelled, to judge by eye).

Needs: python3, numpy, opencv-python-headless, Pillow (for the sheet), macOS 14+ and Xcode command line
tools for cutout. Expect to keep about 1 photo in 30 from a broad search: most fail circle detection.
"""
import argparse
import glob
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
# objcut.swift is shared and lives in video-core; a copy next to this script wins
OBJCUT = next((p for p in (HERE / "objcut.swift", HERE.parent.parent / "video-core" / "scripts" / "objcut.swift")
               if p.exists()), None)
WORK = 1600  # detection runs on a copy this size; the output is warped from the full-size original
EXT = (".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp")


# ---------- reading ----------------------------------------------------------------------------------------

def load(p):
    img = cv2.imread(str(p), cv2.IMREAD_UNCHANGED)
    if img is None:
        return None
    if img.dtype == np.uint16:
        img = (img / 257).astype(np.uint8)
    if img.ndim == 2:
        img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    elif img.shape[2] == 4:  # transparent PNG: flatten on black
        a = img[..., 3:4].astype(np.float32) / 255
        img = (img[..., :3].astype(np.float32) * a).astype(np.uint8)
    return img


def prepare(img, it):
    h, w = img.shape[:2]
    if it.get("split") in ("L", "R"):
        img = img[:, : w // 2] if it["split"] == "L" else img[:, w // 2:]
        h, w = img.shape[:2]
    if it.get("crop"):
        x0, y0, x1, y1 = it["crop"]
        img = img[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
    return img


# ---------- the photo modes: find the circle in the picture ---------------------------------------------------

def border_info(img):
    h, w = img.shape[:2]
    b = max(3, int(0.025 * min(h, w)))
    strip = np.concatenate([img[:b].reshape(-1, 3), img[-b:].reshape(-1, 3),
                            img[:, :b].reshape(-1, 3), img[:, -b:].reshape(-1, 3)]).astype(np.float32)
    med = np.median(strip, 0)
    return med, float((np.abs(strip - med).max(1) < 28).mean())


def fill_holes(mask):
    h, w = mask.shape
    ff = cv2.bitwise_not(mask)
    pad = np.zeros((h + 2, w + 2), np.uint8)
    for seed in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        if ff[seed[1], seed[0]] == 255:
            cv2.floodFill(ff, pad, seed, 128)
    return cv2.bitwise_or(mask, (ff == 255).astype(np.uint8) * 255)


def robust_fit(mask):
    """The main disc of a blob: the inscribed circle, then a least-squares fit on the rim points near it."""
    dt = cv2.distanceTransform((mask > 0).astype(np.uint8), cv2.DIST_L2, 5)
    _, r_in, _, c = cv2.minMaxLoc(dt)
    if r_in < 5:
        return None
    cx, cy = c
    cnts, _ = cv2.findContours((mask > 0).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    pts = np.concatenate([k.reshape(-1, 2) for k in cnts]).astype(np.float64)
    r = r_in
    for _ in range(6):
        d = np.hypot(pts[:, 0] - cx, pts[:, 1] - cy)
        inl = pts[np.abs(d - r) < 0.06 * r]
        if len(inl) < 30:
            break
        A = np.c_[2 * inl[:, 0], 2 * inl[:, 1], np.ones(len(inl))]
        sol, *_ = np.linalg.lstsq(A, (inl ** 2).sum(1), rcond=None)
        cx, cy = sol[0], sol[1]
        r = float(np.sqrt(sol[2] + cx ** 2 + cy ** 2))
    d = np.hypot(pts[:, 0] - cx, pts[:, 1] - cy)
    inl = pts[np.abs(d - r) < 0.04 * r]
    ang = np.arctan2(inl[:, 1] - cy, inl[:, 0] - cx)
    cover = len(np.unique((ang / (2 * np.pi) * 72).astype(int))) / 72.0  # how much of the rim was found
    return dict(cx=float(cx), cy=float(cy), r=float(r), cover=float(cover))


def backdrop_surface(img):
    """A smooth colour surface fitted to the border band, so a lit gradient backdrop still reads as plain."""
    h, w = img.shape[:2]
    b = max(3, int(0.03 * min(h, w)))
    yy, xx = np.mgrid[0:h, 0:w]
    band = np.zeros((h, w), bool)
    band[:b] = band[-b:] = True
    band[:, :b] = band[:, -b:] = True
    ys, xs = yy[band], xx[band]
    step = max(1, len(ys) // 20000)
    ys, xs = ys[::step], xs[::step]

    def basis(x, y):
        x = x / w - 0.5
        y = y / h - 0.5
        return np.stack([np.ones_like(x), x, y, x * x, y * y, x * y], -1)

    A = basis(xs.astype(np.float32), ys.astype(np.float32))
    vals = img[ys, xs].astype(np.float32)
    coef, *_ = np.linalg.lstsq(A, vals, rcond=None)
    res = np.abs(A @ coef - vals).max(1)
    keep = res < np.percentile(res, 80)
    coef, *_ = np.linalg.lstsq(A[keep], vals[keep], rcond=None)
    surf = (basis(xx.astype(np.float32), yy.astype(np.float32)) @ coef).astype(np.float32)
    return surf, float(np.percentile(np.abs(A @ coef - vals).max(1), 90))


def threshold_mask(img, thr=None):
    surf, _ = backdrop_surface(img)
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    bgl = cv2.cvtColor(np.clip(surf, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
    d8 = np.clip(np.sqrt(((lab - bgl) ** 2).sum(2)) * 2, 0, 255).astype(np.uint8)
    if thr is None:
        t, _ = cv2.threshold(d8, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        t = max(t, 30)
    else:
        t = thr
    m = (d8 > t).astype(np.uint8) * 255
    k = max(3, int(min(img.shape[:2]) * 0.006)) | 1
    se = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, se), cv2.MORPH_OPEN, se)
    return fill_holes(m)


def largest_component(m, near=None):
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m, 8)
    if n <= 1:
        return None
    if near is not None:
        x, y = int(near[0]), int(near[1])
        if 0 <= y < m.shape[0] and 0 <= x < m.shape[1] and lab[y, x] > 0:
            return (lab == lab[y, x]).astype(np.uint8) * 255
    return (lab == 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))).astype(np.uint8) * 255


def edge_score(gray, cx, cy, r):
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    t = np.linspace(0, 2 * np.pi, 360, endpoint=False)
    xs = np.clip((cx + r * np.cos(t)).astype(int), 0, gray.shape[1] - 1)
    ys = np.clip((cy + r * np.sin(t)).astype(int), 0, gray.shape[0] - 1)
    return float((np.abs(gx[ys, xs] * np.cos(t) + gy[ys, xs] * np.sin(t)) > 25).mean())


def hough(gray, rmin, rmax, hint=None):
    best = None
    g = cv2.GaussianBlur(gray, (5, 5), 1.5)
    for p2 in (0.9, 0.8, 0.7, 0.6):
        cs = cv2.HoughCircles(g, cv2.HOUGH_GRADIENT_ALT, dp=1.5, minDist=10, param1=150, param2=p2,
                              minRadius=int(rmin), maxRadius=int(rmax))
        if cs is None:
            continue
        for cx, cy, r in cs[0]:
            if hint is not None and (np.hypot(cx - hint[0], cy - hint[1]) > 0.15 * hint[2]
                                     or abs(r - hint[2]) > 0.15 * hint[2]):
                continue
            s = edge_score(gray, cx, cy, r) * (r / rmax) ** 0.5
            if best is None or s > best[3]:
                best = (float(cx), float(cy), float(r), s)
        if best is not None and best[3] > 0.5:
            break
    return best


def ring_search(g, cx0, cy0, r0, ct, st, rs, ds, polarity):
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
    best = None
    for r in rs:
        for dy in ds:
            for dx in ds:
                xs = np.clip((cx0 + dx + r * ct).astype(int), 0, g.shape[1] - 1)
                ys = np.clip((cy0 + dy + r * st).astype(int), 0, g.shape[0] - 1)
                v = gx[ys, xs] * ct + gy[ys, xs] * st
                v = np.abs(v) if polarity == 0 else -polarity * v if polarity else v
                s = float(np.median(v) * 0.5 + v.mean() * 0.5)
                if best is None or s > best[3]:
                    best = (cx0 + dx, cy0 + dy, r, s)
    return best


def refine(img, cx, cy, r, span=0.06, polarity=0):
    """Snap a rough circle to the strongest edge ring nearby. polarity 0 = any edge, 1 = darker outside,
    -1 = brighter outside."""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    g = cv2.GaussianBlur(gray, (0, 0), max(1.0, r / 300)).astype(np.float32)
    t = np.linspace(0, 2 * np.pi, 360, endpoint=False)
    best = (cx, cy, r, -1e9)
    for step in (span, span / 4, span / 16):
        bx, by, br, _ = best
        cand = ring_search(g, bx, by, br, np.cos(t), np.sin(t), np.linspace(br * (1 - step), br * (1 + step), 9),
                           np.linspace(-step, step, 9) * br, polarity)
        if cand[3] > best[3]:
            best = cand
    return best[:3]


def detect(img, mode="auto", hint=None, thr=None):
    """hint = (cx, cy, r) in this image's pixels. Returns dict(cx, cy, r, plain, mask, fg, score, method) or None."""
    h, w = img.shape[:2]
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    bg, frac = border_info(img)
    _, resid = backdrop_surface(img)
    out = dict(plain=bool(frac > 0.9 or resid < 14), bg=bg.tolist(), mask=None, fg=None)

    if mode == "manual":
        out.update(cx=hint[0], cy=hint[1], r=hint[2], method="manual", score=1.0)
        return out
    if mode == "iris":
        # eyelids hide the top and bottom of an iris: score only the side arcs, dark inside and bright outside
        g = cv2.GaussianBlur(gray, (0, 0), max(1.0, hint[2] / 120)).astype(np.float32)
        t = np.concatenate([np.linspace(-0.9, 0.9, 60), np.linspace(np.pi - 0.9, np.pi + 0.9, 60)])
        ct, st = np.cos(t), np.sin(t)
        cx0, cy0, r0 = hint
        b = ring_search(g, cx0, cy0, r0, ct, st, np.linspace(r0 * 0.85, r0 * 1.15, 31),
                        np.linspace(-0.12, 0.12, 13) * r0, None)
        b = ring_search(g, b[0], b[1], b[2], ct, st, np.linspace(b[2] * 0.98, b[2] * 1.02, 9),
                        np.linspace(-0.02, 0.02, 9) * b[2], None)
        out.update(cx=float(b[0]), cy=float(b[1]), r=float(b[2]), method="iris", score=1.0)
        return out
    if mode == "eclipse":
        # the dark disc inside the bright corona: the largest hole in the bright mask
        t = thr or max(40, int(np.percentile(gray, 90) * 0.5))
        bright = (gray > t).astype(np.uint8) * 255
        filled = fill_holes(bright)
        holes = cv2.morphologyEx(cv2.subtract(filled, bright), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        comp = largest_component(holes, near=hint[:2] if hint else None)
        f = robust_fit(comp) if comp is not None else None
        if not f:
            return None
        out.update(f, method="eclipse", score=f["cover"])
        return out
    if mode in ("auto", "threshold") and (out["plain"] or mode == "threshold"):
        m = threshold_mask(img, thr)
        out["fg"] = m
        comp = largest_component(m, near=hint[:2] if hint else None)
        if comp is not None:
            f = robust_fit(comp)
            if f and f["r"] > 0.05 * min(h, w):
                out.update(f, method="threshold", score=f["cover"], mask=comp)
                if f["cover"] > 0.6 or mode == "threshold":
                    return out
    rmin = hint[2] * 0.85 if hint else 0.12 * min(h, w)
    rmax = hint[2] * 1.15 if hint else 0.55 * min(h, w)
    hb = hough(gray, rmin, rmax, hint)
    if hb and ("score" not in out or hb[3] > out["score"]):
        out.update(cx=hb[0], cy=hb[1], r=hb[2], method="hough", score=hb[3], mask=None)
    return out if "r" in out else None


def smooth_fill(out, valid):
    size = out.shape[0]
    small = cv2.resize(out, (size // 8, size // 8), interpolation=cv2.INTER_AREA)
    vs = cv2.resize(valid, (size // 8, size // 8), interpolation=cv2.INTER_NEAREST)
    small = cv2.inpaint(small, 255 - vs, 5, cv2.INPAINT_TELEA)
    est = cv2.resize(cv2.GaussianBlur(small, (0, 0), 3), (size, size), interpolation=cv2.INTER_CUBIC)
    a = np.minimum(cv2.GaussianBlur(valid.astype(np.float32) / 255, (0, 0), size * 0.01)[..., None], valid[..., None] / 255.0)
    return (out * a + est * (1 - a)).clip(0, 255).astype(np.uint8)


def isolate(img, out, det, M, size, grow_frac=0.012):
    """On a plain museum backdrop keep the object (its mask, a little grown) and replace the rest with a smooth
    backdrop taken from the real backdrop: removes colour bars, rulers, a second object, labels."""
    h, w = img.shape[:2]
    rpx = det["r"] * M[0, 0]
    m = cv2.warpAffine(det["mask"], M, (size, size), flags=cv2.INTER_LINEAR)
    grow = int(rpx * grow_frac * 3.33) | 1
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (grow, grow)))
    valid = cv2.warpAffine(np.full((h, w), 255, np.uint8), M, (size, size), flags=cv2.INTER_NEAREST)
    known = cv2.bitwise_and(valid, cv2.bitwise_not(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (grow * 4, grow * 4)))))
    if det.get("fg") is not None:
        fg = cv2.dilate(cv2.warpAffine(det["fg"], M, (size, size), flags=cv2.INTER_LINEAR),
                        cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (grow * 3, grow * 3)))
        known = cv2.bitwise_and(known, cv2.bitwise_not(fg))
    n = size // 8
    small = cv2.resize(out, (n, n), interpolation=cv2.INTER_AREA)
    ks = (cv2.resize(known, (n, n), interpolation=cv2.INTER_AREA) > 250).astype(np.uint8) * 255
    if ks.mean() < 5:
        est = np.empty_like(out, dtype=np.float32)
        est[:] = np.array(det["bg"], np.float32)
    else:
        small = cv2.inpaint(small, 255 - ks, 7, cv2.INPAINT_TELEA)
        est = cv2.resize(cv2.GaussianBlur(small, (0, 0), 4), (size, size), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    m = cv2.bitwise_and(m, cv2.erode(valid, np.ones((3, 3), np.uint8)))  # replicated border never counts as object
    a = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), rpx * 0.02)[..., None]
    grain = np.random.default_rng(7).normal(0, 1.6, out.shape[:2])[..., None].astype(np.float32)  # not plastic-smooth
    return (out.astype(np.float32) * a + (est + grain) * (1 - a)).clip(0, 255).astype(np.uint8)


def render_photo(img, det, size, radius, max_up):
    h, w = img.shape[:2]
    s = radius / det["r"]
    c = size / 2.0
    if s > max_up:
        return None, f"would enlarge {s:.2f}x (over --max-up {max_up}): too soft; find a bigger original"
    M = np.float32([[s, 0, c - s * det["cx"]], [0, s, c - s * det["cy"]]])
    half = c / s
    over = max(0, half - det["cx"], half - det["cy"], det["cx"] + half - w, det["cy"] + half - h) * s
    if over > 2 and not det["plain"]:
        return None, f"overflow {over:.0f}px on a busy backdrop (try --mode cutout, or a wider photo)"
    out = cv2.warpAffine(img, M, (size, size), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC,
                         borderMode=cv2.BORDER_REPLICATE)
    if det["plain"] and det.get("mask") is not None:
        out = isolate(img, out, det, M, size)
    elif over > 2:
        valid = cv2.warpAffine(np.full((h, w), 255, np.uint8), M, (size, size), flags=cv2.INTER_NEAREST)
        out = smooth_fill(out, valid)
    return out, dict(scale=round(s, 3), overflow=round(over, 1))


# ---------- cutout: Apple Vision lifts the object onto a plain ground -------------------------------------------

def cutout(img):
    """RGBA of the main object, via objcut.swift. The photo is padded first (edge pixels repeated) so an object
    that fills its whole photo still reads as an object, not as the background."""
    k = min(1.0, 2048 / max(img.shape[:2]))
    if k < 1:
        img = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    pad = int(0.35 * max(img.shape[:2]))
    img = cv2.copyMakeBorder(img, pad, pad, pad, pad, cv2.BORDER_REPLICATE)
    if OBJCUT is None:
        return None, "objcut.swift not found (install the video-core skill next to this one)"
    with tempfile.TemporaryDirectory() as d:
        a, b = Path(d) / "in.png", Path(d) / "out.png"
        cv2.imwrite(str(a), img)
        r = subprocess.run(["swift", str(OBJCUT), str(a), str(b)], capture_output=True, text=True)
        if r.returncode or not b.exists():
            return None, (r.stderr or r.stdout).strip()[-200:] or "objcut.swift failed"
        return cv2.imread(str(b), cv2.IMREAD_UNCHANGED), None


def render_cutout(rgba, size, radius, ground, max_up):
    al = rgba[..., 3]
    solid = fill_holes((al > 128).astype(np.uint8) * 255)  # a spoked wheel or a ring sizes by its rim, not its spokes
    n, lab, st, cen = cv2.connectedComponentsWithStats((solid > 0).astype(np.uint8))
    if n <= 1:
        return None, "nothing cut out"
    j = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))  # the object, not specks
    cx, cy = cen[j]
    r = math.sqrt(st[j, cv2.CC_STAT_AREA] / math.pi)  # area-equivalent radius: irregular objects sit the same size
    s = radius / r
    if s > max_up:
        return None, f"would enlarge {s:.2f}x (over --max-up {max_up})"
    M = np.float32([[s, 0, size / 2 - s * cx], [0, s, size / 2 - s * cy]])
    interp = cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC
    rgb = cv2.warpAffine(rgba[..., :3], M, (size, size), flags=interp, borderValue=0).astype(np.float32)
    a = cv2.warpAffine(al, M, (size, size), flags=cv2.INTER_LINEAR, borderValue=0).astype(np.float32)[..., None] / 255
    out = rgb * a + np.array(ground, np.float32) * (1 - a)
    return out.clip(0, 255).astype(np.uint8), dict(scale=round(s, 3), roundness=round(st[j, cv2.CC_STAT_AREA] / (math.pi * (max(st[j, 2], st[j, 3]) / 2) ** 2), 3))


# ---------- one item ----------------------------------------------------------------------------------------

def sharpness(img, size, radius):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    yy, xx = np.mgrid[0:size, 0:size]
    inside = (xx - size / 2) ** 2 + (yy - size / 2) ** 2 < (radius * 0.92) ** 2
    return round(float(cv2.Laplacian(g, cv2.CV_32F)[inside].var()), 1)


def process(it, args, outdir):
    src = Path(it["src"])
    name = it.get("name") or (src.stem + (f"_{it['split']}" if it.get("split") else ""))
    rep = {k: v for k, v in it.items()}
    rep["name"] = name
    img = load(src)
    if img is None:
        rep["status"] = "unreadable"
        return rep
    img = prepare(img, it)
    mode = it.get("mode", args.mode)
    rep["mode"] = mode
    wide = None
    if mode == "cutout":
        rgba, err = cutout(img)
        if rgba is None:
            rep["status"] = "cutout failed: " + err
            return rep
        out, info = render_cutout(rgba, args.size, args.radius, args.ground_bgr, args.max_up)
        if out is not None and args.wide:
            wide, _ = render_cutout(rgba, args.wide, args.radius, args.ground_bgr, args.max_up)
    else:
        h, w = img.shape[:2]
        k = min(1.0, WORK / max(h, w))
        work = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < 1 else img
        hint = None
        if it.get("hint"):
            hx, hy, hr = it["hint"]
            hint = (hx * w * k, hy * h * k, hr * w * k)
        if mode in ("iris", "manual") and hint is None:
            rep["status"] = f"{mode} needs a hint [cx, cy, r]"
            return rep
        det = detect(work, mode, hint, it.get("thr"))
        if det is None:
            rep["status"] = "no circle found (try a hint, a crop, or --mode cutout)"
            return rep
        if it.get("refine"):
            det["cx"], det["cy"], det["r"] = refine(work, det["cx"], det["cy"], det["r"])
            det["method"] += "+refine"
        rep.update(method=det["method"], score=round(float(det["score"]), 3), plain=det["plain"])
        full = dict(det, cx=det["cx"] / k, cy=det["cy"] / k, r=det["r"] / k)  # back to the original's pixels
        for m in ("mask", "fg"):
            if det.get(m) is not None:
                full[m] = cv2.resize(det[m], (w, h), interpolation=cv2.INTER_LINEAR if m == "mask" else cv2.INTER_NEAREST)
        rep["r_source"] = round(full["r"], 1)
        out, info = render_photo(img, full, args.size, args.radius, args.max_up)
        if out is not None and args.wide:
            wide, why = render_photo(img, full, args.wide, args.radius, args.max_up)
            if wide is None:
                rep["wide"] = "no: " + why
    if out is None:
        rep["status"] = info
        return rep
    rep.update(info)
    cv2.imwrite(str(outdir / f"{name}.jpg"), out, [cv2.IMWRITE_JPEG_QUALITY, 92])
    if wide is not None:
        cv2.imwrite(str(outdir / "wide" / f"{name}.jpg"), wide, [cv2.IMWRITE_JPEG_QUALITY, 92])
        rep["wide"] = True
    rep["sharp"] = sharpness(out, args.size, args.radius)
    rep["status"] = "ok"
    return rep


def sheet(reps, outdir, size):
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print("Pillow not installed: no sheet")
        return
    ok = [r for r in reps if r.get("status") == "ok"]
    if not ok:
        return
    S, cols = 200, 8
    rows = math.ceil(len(ok) / cols)
    im = Image.new("RGB", (cols * S, rows * (S + 18)), (40, 40, 40))
    d = ImageDraw.Draw(im)
    for k, r in enumerate(ok):
        t = Image.open(outdir / f"{r['name']}.jpg").convert("RGB").resize((S, S))
        x, y = (k % cols) * S, (k // cols) * (S + 18)
        im.paste(t, (x, y))
        d.ellipse([x + S / 2 - S * 0.3, y + S / 2 - S * 0.3, x + S / 2 + S * 0.3, y + S / 2 + S * 0.3], outline=(255, 60, 60))
        d.text((x + 3, y + S + 3), r["name"][:30], fill="white")
    im.save(outdir / "_sheet.jpg", quality=88)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("items", nargs="+", help="ITEMS.json, or image files / folders / globs")
    ap.add_argument("outdir")
    ap.add_argument("--mode", default="auto", choices=["auto", "threshold", "eclipse", "iris", "manual", "cutout"])
    ap.add_argument("--size", type=int, default=1080)
    ap.add_argument("--radius", type=float, default=None, help="default 30%% of --size (324 at 1080)")
    ap.add_argument("--wide", type=int, default=1536)
    ap.add_argument("--max-up", type=float, default=1.6)
    ap.add_argument("--ground", default="#000000", help="cutout ground colour")
    args = ap.parse_args()
    args.radius = args.radius or round(args.size * 0.3)
    g = args.ground.lstrip("#")
    args.ground_bgr = [int(g[4:6], 16), int(g[2:4], 16), int(g[0:2], 16)]

    if len(args.items) == 1 and args.items[0].endswith(".json"):
        base = Path(args.items[0]).resolve().parent
        items = json.loads(Path(args.items[0]).read_text())
        for it in items:
            if not Path(it["src"]).is_absolute():
                it["src"] = str(base / it["src"])
    else:
        files = []
        for a in args.items:
            p = Path(a)
            files += sorted(str(q) for q in p.iterdir() if q.suffix.lower() in EXT) if p.is_dir() else sorted(glob.glob(a))
        items = [{"src": f} for f in files]
    if not items:
        sys.exit("no images")
    outdir = Path(args.outdir)
    (outdir / "wide").mkdir(parents=True, exist_ok=True)
    reps = []
    for it in items:
        r = process(it, args, outdir)
        reps.append(r)
        extra = f"scale {r.get('scale')}  sharp {r.get('sharp')}  {r.get('method') or ''}" if r["status"] == "ok" else ""
        print(f"{r['name'][:40]:40s} {r['status'][:70]}  {extra}", flush=True)
    (outdir / "shapelock.json").write_text(json.dumps(reps, indent=1, default=str))
    sheet(reps, outdir, args.size)
    good = sum(r["status"] == "ok" for r in reps)
    print(f"{good} of {len(reps)} lined up at radius {args.radius} on {args.size} -> {outdir}/ (look at _sheet.jpg: "
          "the red ring is where every circle should sit)")


if __name__ == "__main__":
    main()
