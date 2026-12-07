#!/usr/bin/env python3
"""Line generated stills back up so a locked camera never jumps.

Every image edit drifts a little (one image model zoomed about 1.2% per chained edit across a 15-frame
timelapse). This matches each still to the still it was edited from (similar content, many matches), chains
those transforms back to the master, and writes every still warped onto the master's camera.

frames.json maps each name to its file and its parent (the still it was edited from); the master has no parent:
  {"c1": {"path": "stills/c1.png"},
   "c2": {"path": "stills/c2.png", "parent": "c1"},
   "g2": {"path": "stills/g2.png", "parent": "c2"}}

Usage (OpenCV is not needed anywhere else, so run it through uv):
  uv run --with opencv-python-headless --with numpy python align_stills.py frames.json aligned/ --rows 0.42:0.85
--rows is the band of the frame (fractions of the height) that never changes: the hero, its base, the buildings
beside it. Keep anything that changes (sky, crowds, weather) out of it.
Prints matches, inliers and the scale and shift to the master per still; a scale far from 1 or few inliers means
check that still by eye. SIFT features, a similarity transform (scale, rotation, shift) with RANSAC.
"""
import argparse, json, os
import cv2
import numpy as np

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("frames"); ap.add_argument("outdir")
ap.add_argument("--rows", default="0.4:0.85", help="static band, as fractions of the height (default 0.4:0.85)")
a = ap.parse_args()
spec = json.load(open(a.frames)); base = os.path.dirname(os.path.abspath(a.frames))
master = next(n for n, v in spec.items() if not v.get("parent"))
def load(n):
    p = spec[n]["path"]; im = cv2.imread(p if os.path.isabs(p) else os.path.join(base, p))
    if im is None: raise SystemExit(f"can't read {p}")
    return im
ref = load(master); H, W = ref.shape[:2]
r0, r1 = (float(x) for x in a.rows.split(":"))
mask = np.zeros((H, W), np.uint8); mask[int(r0 * H):int(r1 * H), :] = 255
sift = cv2.SIFT_create(8000); clahe = cv2.createCLAHE(3.0, (8, 8))
cache = {}
def feats(n):
    if n not in cache:
        im = load(n)
        if im.shape[:2] != (H, W): im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)
        cache[n] = (im, *sift.detectAndCompute(clahe.apply(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)), mask))
    return cache[n]
T = {master: np.eye(3)}
def solve(n):
    if n in T: return T[n]
    p = spec[n]["parent"]; Tp = solve(p)
    (_, k, d), (_, kp, dp) = feats(n), feats(p)
    m = cv2.BFMatcher().knnMatch(d, dp, k=2)
    good = [x for x, y in m if x.distance < 0.72 * y.distance]
    src = np.float32([k[x.queryIdx].pt for x in good]); dst = np.float32([kp[x.trainIdx].pt for x in good])
    M, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=2.0, maxIters=8000)
    if M is None: raise SystemExit(f"{n}: no transform found against {p}")
    T[n] = Tp @ np.vstack([M, [0, 0, 1]])
    A = T[n]
    print(f"{n} <- {p}: matches {len(good)}, inliers {int(inl.sum())}; to {master}: scale {np.hypot(A[0,0], A[1,0]):.4f}, "
          f"shift {A[0,2]:.1f}, {A[1,2]:.1f}")
    return T[n]
os.makedirs(a.outdir, exist_ok=True)
for n in spec:
    M = solve(n)
    out = cv2.warpAffine(feats(n)[0], M[:2], (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    cv2.imwrite(os.path.join(a.outdir, f"{n}.png"), out)
print(f"wrote {len(spec)} stills to {a.outdir}. Stills that shrank have reflected edges: crop ~5% in the edit.")
