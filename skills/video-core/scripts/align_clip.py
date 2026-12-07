#!/usr/bin/env python3
"""Line a generated clip up with aligned stills, so a video shot drops into a locked-camera timelapse without a jump.

A first+last frame clip (Veo and others) starts and ends near two of your stills but comes back at its own size,
slightly shifted, and with its own colour drift (a dusk sky can go pink, then teal). This:
  1. matches every clip frame (upscaled to the still size) to whichever end still it looks more like, on the band of
     the frame that never changes (SIFT, similarity transform, RANSAC);
  2. fills the frames where moving weather hides the hero (too few inliers) from their neighbours and smooths every
     transform, so the camera holds dead still;
  3. matches each frame's colour (mean and spread of each Lab channel) to a straight blend of the first and last
     stills, so the clip cannot flash a colour the stills around it never had (skip with --no-grade).

Usage (OpenCV is not needed anywhere else, so run it through uv):
  uv run --with opencv-python-headless --with numpy python align_clip.py clip.mp4 first.png last.png aligned_clip/ \
      --rows 0.42:0.85
first.png and last.png are the stills the clip was generated from, already aligned to the master (align_stills.py).
--rows is the static band, as fractions of the height: the hero, its base, the buildings beside it.
Writes aligned_clip/f001.png... at the stills' size and prints how many frames matched directly and the range of
scale and shift. A scale far from 1 means check the clip by eye.
"""
import argparse, os, subprocess
import cv2
import numpy as np

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("clip"); ap.add_argument("first"); ap.add_argument("last"); ap.add_argument("outdir")
ap.add_argument("--rows", default="0.4:0.85", help="static band, as fractions of the height (default 0.4:0.85)")
ap.add_argument("--min-inliers", type=int, default=25, help="below this a frame's transform is filled in (default 25)")
ap.add_argument("--smooth", type=int, default=7, help="frames in the moving average of the transforms (default 7)")
ap.add_argument("--no-grade", action="store_true", help="keep the clip's own colour")
a = ap.parse_args()

first, last = cv2.imread(a.first), cv2.imread(a.last)
H, W = first.shape[:2]
raw = os.path.join(a.outdir, "_raw"); os.makedirs(raw, exist_ok=True)
for f in os.listdir(raw): os.remove(os.path.join(raw, f))
subprocess.run(["ffmpeg", "-v", "error", "-i", a.clip, os.path.join(raw, "f%03d.png")], check=True)
names = sorted(os.listdir(raw))

r0, r1 = (float(x) for x in a.rows.split(":"))
mask = np.zeros((H, W), np.uint8); mask[int(r0 * H):int(r1 * H), :] = 255
sift = cv2.SIFT_create(8000); clahe = cv2.createCLAHE(3.0, (8, 8))
def feats(im): return sift.detectAndCompute(clahe.apply(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)), mask)
def frame(n): return cv2.resize(cv2.imread(os.path.join(raw, n)), (W, H), interpolation=cv2.INTER_LANCZOS4)
REFS = [feats(first), feats(last)]
def match(k, d, rk, rd):
    if d is None or rd is None: return None, 0
    m = cv2.BFMatcher().knnMatch(d, rd, k=2)
    good = [p[0] for p in m if len(p) == 2 and p[0].distance < 0.72 * p[1].distance]
    if len(good) < 12: return None, 0
    src = np.float32([k[g.queryIdx].pt for g in good]); dst = np.float32([rk[g.trainIdx].pt for g in good])
    M, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=2.0, maxIters=8000)
    return M, int(inl.sum()) if inl is not None else 0

params = []
for n in names:
    k, d = feats(frame(n))
    M, inl = max((match(k, d, rk, rd) for rk, rd in REFS), key=lambda x: x[1])
    if M is None or inl < a.min_inliers: params.append(None)
    else: params.append([float(np.hypot(M[0, 0], M[1, 0])), float(np.arctan2(M[1, 0], M[0, 0])), M[0, 2], M[1, 2]])
ok = np.array([p is not None for p in params])
if not ok.any(): raise SystemExit("no frame matched: widen --rows or lower --min-inliers")
idx = np.arange(len(names))
P = np.array([p if p is not None else [np.nan] * 4 for p in params], float)
for c in range(4): P[:, c] = np.interp(idx, idx[ok], P[ok, c])
s = max(1, a.smooth); pad = np.pad(P, ((s // 2, s - 1 - s // 2), (0, 0)), mode="edge")
P = np.array([pad[i:i + s].mean(0) for i in range(len(names))])

def lab(im): return cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
def stats(L): return L.reshape(-1, 3).mean(0), L.reshape(-1, 3).std(0)
S0, S1 = stats(lab(first)), stats(lab(last))
for i, n in enumerate(names):
    sc, rot, tx, ty = P[i]
    M = np.array([[sc * np.cos(rot), -sc * np.sin(rot), tx], [sc * np.sin(rot), sc * np.cos(rot), ty]])
    im = cv2.warpAffine(frame(n), M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    if not a.no_grade:
        L = lab(im); mu, sd = stats(L); t = i / max(1, len(names) - 1)
        L = (L - mu) / np.maximum(sd, 1e-3) * (S0[1] * (1 - t) + S1[1] * t) + (S0[0] * (1 - t) + S1[0] * t)
        im = np.clip(cv2.cvtColor(L.astype(np.float32), cv2.COLOR_LAB2BGR) * 255, 0, 255).astype(np.uint8)
    cv2.imwrite(os.path.join(a.outdir, n), im)
for f in os.listdir(raw): os.remove(os.path.join(raw, f))
os.rmdir(raw)
print(f"{len(names)} frames, {int(ok.sum())} matched directly; scale {P[:, 0].min():.4f}-{P[:, 0].max():.4f}, "
      f"shift x {P[:, 2].min():.1f}..{P[:, 2].max():.1f}, y {P[:, 3].min():.1f}..{P[:, 3].max():.1f} px")
