"""photofilm: a small engine for films made from photos and phone clips (event recaps, photo stories).

Python + OpenCV + ffmpeg, no browser: a 35 s 1080p film renders in about five minutes on an 8 GB Mac.
Import it from your film script, call configure(), build a list of shots, then render().

    import sys; sys.path.insert(0, CORE + '/scripts'); import photofilm as pf
    pf.configure('/path/to/film')            # reads <film>/work/full/<id>.jpg, caches plates in <film>/work/plates
    shots = [pf.room_shot(12, 0, 45), ...]   # Still, Video, Layered, room_shot, burst via align(), ...
    pf.render(shots, 'out/picture.mp4', end_frame)

What is in it (the event-recap skill says when to use each):
- grade_luts / apply_grade: one partial grey-world white balance, exposure toward one median, a gentle S-curve.
- Still: a photo placed so a point sits at a frame point, scale on a log ease, rotation, motion blur, drift,
  an optional alignment warp (bursts) and an extra per-frame zoom (punch-ins, zoom-throughs).
- fit: grow a shot's scale until the photo covers the frame.
- room_crop / room_plate / room_shot: the whole width of a photo framed on all its faces (blurred sides only when
  people need more height). Faces come from eyes.swift output (work/eyes.txt).
- box_around / graded_crop: a crop of any aspect around the faces, graded, for tiles and columns.
- Layered: a background plus layers placed per frame (side-by-side pairs, grids, prints with border and shadow).
- align: ORB similarity transforms that put a burst on its first photo, cached in work/align.json.
- Video: a phone clip with time remapped through monotone keys, frames blended by speed.
- render / stills: frames to ffmpeg (H.264, crf 14, bt709) or to JPEG stills for checking.
Photos are referred to by id: work/full/<id>.jpg, upright, full size.
"""
import json, math, os, subprocess
import numpy as np
import cv2

W, H, FPS = 1920, 1080, 30
ROOT = FULL = PLATES = EYES = None

def configure(root, full='work/full', plates='work/plates', eyes='work/eyes.txt', size=(1920, 1080), fps=30):
    global ROOT, FULL, PLATES, EYES, W, H, FPS
    ROOT = os.path.abspath(root); FULL = os.path.join(ROOT, full); PLATES = os.path.join(ROOT, plates)
    EYES = os.path.join(ROOT, eyes); W, H = size; FPS = fps
    os.makedirs(PLATES, exist_ok=True)

# ---------------------------------------------------------------- grade
def grade_luts(img, wb=0.6, expo=0.55, target=0.42):
    small = cv2.resize(img, (img.shape[1] // 8, img.shape[0] // 8), interpolation=cv2.INTER_AREA)
    f = small.astype(np.float32) / 255
    lum = f.mean(2); m = (lum > 0.06) & (lum < 0.94)
    means = f[m].mean(0)
    g = (means.mean() / means) ** wb
    med = np.median((f * g).mean(2)[m])
    e = (target / med) ** expo
    x = np.linspace(0, 1, 256)
    luts = []
    for c in range(3):
        y = np.clip(x * g[c] * e, 0, 1)
        y = y * 0.78 + (y * y * (3 - 2 * y)) * 0.22
        luts.append(np.clip(y * 255 + 0.5, 0, 255).astype(np.uint8))
    return luts

def apply_grade(img, luts, sat=0.93, tint=(7, 0, -3)):
    out = np.dstack([cv2.LUT(img[:, :, c], luts[c]) for c in range(3)]).astype(np.float32)
    l = out.mean(2, keepdims=True)
    out = l + (out - l) * sat
    sh = (1 - l / 255) ** 2
    for c in range(3):                # a cool tint in the shadows (B, G, R); (0, 0, 0) for none
        if tint[c]: out[:, :, c:c + 1] += tint[c] * sh
    return np.clip(out, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- plates
_plate_cache = {}
def plate(key, src_path, max_scale, warp=None, ref_size=None, luts=None, wb=0.6):
    """A graded copy of a photo at the size the film needs (max_scale x full), cached on disk.
    warp: 2x3 matrix mapping this photo into a reference photo's pixels (bursts), ref_size its (w, h)."""
    if key in _plate_cache: return _plate_cache[key]
    path = os.path.join(PLATES, f'{key}.png')
    q = min(1.0, max_scale * 1.15)
    meta = path + '.json'
    if os.path.exists(path) and os.path.exists(meta):
        img = cv2.imread(path); q = json.load(open(meta))['q']
    else:
        img = cv2.imread(src_path)
        if warp is not None:
            img = cv2.warpAffine(img, warp, ref_size, flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
        if q < 1.0 and not key.startswith('room_'):
            img = cv2.resize(img, (int(img.shape[1] * q), int(img.shape[0] * q)), interpolation=cv2.INTER_AREA)
        if not key.startswith('room_'): img = apply_grade(img, luts if luts is not None else grade_luts(img, wb=wb))
        if key.startswith('room_'): q = 1.0
        cv2.imwrite(path, img, [cv2.IMWRITE_PNG_COMPRESSION, 1]); json.dump({'q': q}, open(meta, 'w'))
    _plate_cache[key] = (img, q)
    return img, q

# ---------------------------------------------------------------- shots
def smooth(u): return u * u * (3 - 2 * u)
def ease_in(u, p=2.2): return u ** p
def ease_out(u, p=2.0): return 1 - (1 - u) ** p

class Still:
    """A photo placed so its point `a` (full-size pixels) sits at frame point `at`, at scale s (frame px per
    full px), turned by rot degrees. s runs s0 -> s1 over the shot on a log scale with `ease`."""
    def __init__(self, key, start, end, a, at, s0, s1=None, rot=0.0, ease=smooth, size=None, blur=None,
                 drift=0.0, warp=None, ref=None, luts=None, extra=None, wb=0.6):
        self.key, self.start, self.end = key, start, end
        self.src = os.path.join(FULL, f'{key.split("@")[0]}.jpg') if isinstance(key, str) else os.path.join(FULL, f'{key}.jpg')
        self.a, self.at, self.s0, self.s1, self.rot, self.ease = a, at, s0, s1 or s0, rot, ease
        self.blur, self.drift, self.warp, self.ref, self.luts, self.extra = blur, drift, warp, ref, luts, extra
        self.size = size; self.wb = wb
        self.seed = sum(ord(c) for c in str(key))
    def scale(self, f):
        u = 0 if self.end - 1 <= self.start else (f - self.start) / (self.end - 1 - self.start)
        u = min(max(u, 0), 1)
        s = self.s0 * (self.s1 / self.s0) ** self.ease(u)
        if self.extra: s *= self.extra(f)
        return s
    def matrix(self, f, s=None):
        s = self.scale(f) if s is None else s
        th = math.radians(self.rot); c, si = math.cos(th) * s, math.sin(th) * s
        ax, ay = self.a; fx, fy = self.at
        if self.drift:
            fx += self.drift * math.sin(f * 0.21 + self.seed % 7)
            fy += self.drift * math.cos(f * 0.17 + self.seed % 5)
        return np.array([[c, -si, fx - (c * ax - si * ay)], [si, c, fy - (si * ax + c * ay)]], np.float64)
    def covers(self, f):
        w, h = self.size
        M = np.vstack([self.matrix(f), [0, 0, 1]]); Mi = np.linalg.inv(M)
        for X, Y in [(0, 0), (W, 0), (0, H), (W, H)]:
            x, y, _ = Mi @ [X, Y, 1]
            if x < -1 or y < -1 or x > w + 1 or y > h + 1: return False
        return True
    def render(self, f):
        smax = max(self.s0, self.s1) * (1.35 if self.extra else 1.0)
        key = f'{self.key}' if self.warp is None else f'{self.key}@{self.ref}'
        img, q = plate(key, self.src, smax, warp=self.warp, ref_size=self.size, luts=self.luts, wb=self.wb)
        def one(ff):
            M = self.matrix(ff).copy(); M[:, :2] /= q
            return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LANCZOS4 if q >= 0.999 else cv2.INTER_CUBIC,
                                  borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
        n = self.blur(f) if self.blur else 1
        if n <= 1: return one(f)
        acc = np.zeros((H, W, 3), np.float32)
        for i in range(n): acc += one(f - 0.5 + (i + 0.5) / n * 0.9)
        return (acc / n).astype(np.uint8)

def size_of(key):
    p = os.path.join(FULL, f'{key}.jpg')
    im = cv2.imread(p, cv2.IMREAD_REDUCED_COLOR_8); return (im.shape[1] * 8, im.shape[0] * 8) if im is not None else None

_sizes = {}
def fullsize(key):
    if key not in _sizes:
        h, w = cv2.imread(os.path.join(FULL, f'{key}.jpg')).shape[:2]; _sizes[key] = (w, h)
    return _sizes[key]

def fit(shot, f=None):
    """Grow the scale until the photo covers the frame (keeps the anchor where it is)."""
    for _ in range(80):
        ok = all(shot.covers(ff) for ff in range(shot.start, shot.end, 3))
        if ok: return shot
        shot.s0 *= 1.015; shot.s1 *= 1.015
    print('WARN no cover', shot.key)
    return shot

class Video:
    """Frames of a phone clip with time remapped through keys [(film_s, src_s)], blended when fast."""
    def __init__(self, start, end, frames_dir, src_fps, keys, s=1.0):
        self.start, self.end, self.dir, self.fps, self.keys, self.s = start, end, frames_dir, src_fps, keys, s
        self.n = len(os.listdir(frames_dir)); self.luts = None
    def src_time(self, f):
        t = (f - self.start) / FPS
        xs = np.array([k[0] for k in self.keys]); ys = np.array([k[1] for k in self.keys])
        return float(pchip(xs, ys, t))
    def frame(self, i):
        i = int(min(max(i, 0), self.n - 1))
        return cv2.imread(os.path.join(self.dir, f'{i + 1:04d}.jpg'))
    def render(self, f):
        t0, t1 = self.src_time(f), self.src_time(f + 1)
        speed = max(abs(t1 - t0) * self.fps, 1e-6)
        n = int(min(max(round(speed * 0.55), 1), 9))
        acc = None
        for j in range(n):
            t = t0 + (t1 - t0) * (j / n) * 0.55
            fr = self.frame(round(t * self.fps)).astype(np.float32)
            acc = fr if acc is None else acc + fr
        img = (acc / n).astype(np.uint8)
        if self.luts is None: self.luts = grade_luts(self.frame(round(self.keys[0][1] * self.fps)))
        img = apply_grade(img, self.luts)
        if self.s != 1.0:
            M = np.array([[self.s, 0, 960 - self.s * 960], [0, self.s, 540 - self.s * 540]])
            img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC)
        return img

def pchip(x, y, t):
    """Monotone cubic interpolation (Fritsch-Carlson), so the remapped clip never runs backwards."""
    if t <= x[0]: return y[0]
    if t >= x[-1]: return y[-1]
    h = np.diff(x); d = np.diff(y) / h
    m = np.zeros_like(y)
    m[0], m[-1] = d[0], d[-1]
    for k in range(1, len(x) - 1):
        if d[k - 1] * d[k] <= 0: m[k] = 0
        else:
            w1, w2 = 2 * h[k] + h[k - 1], h[k] + 2 * h[k - 1]
            m[k] = (w1 + w2) / (w1 / d[k - 1] + w2 / d[k])
    k = np.searchsorted(x, t) - 1; hk = h[k]; s = (t - x[k]) / hk
    h00, h10, h01, h11 = 2*s**3 - 3*s**2 + 1, s**3 - 2*s**2 + s, -2*s**3 + 3*s**2, s**3 - s**2
    return h00 * y[k] + h10 * hk * m[k] + h01 * y[k + 1] + h11 * hk * m[k + 1]

# ---------------------------------------------------------------- whole-room framing
def faces_of(i, min_frac=0.022):
    out = []
    if not os.path.exists(EYES): return out
    for line in open(EYES):
        p = line.split()
        if int(p[0].split('.')[0]) != i: continue
        x, y, w, h = map(float, p[1:5])
        out.append((x, y, w, h))
    H_ = fullsize(i)[1]
    return [f for f in out if f[3] >= min_frac * H_]

def room_crop(i, extra_top=None):
    """The whole width of the photo, placed so every face (and what is above them) is in; when the people
    need more height than a 16:9 slice of the full width gives, keep the height and blur the sides."""
    w, h = fullsize(i)
    fs = faces_of(i)
    top = min([f[1] for f in fs] + ([extra_top] if extra_top is not None else [])) - 0.05 * h if fs else 0.3 * h
    bot = max(f[1] + f[3] for f in fs) + 0.13 * h if fs else 0.8 * h
    ch = w * 9 / 16
    need = bot - top
    if need <= ch:
        cy = min(max((top + bot) / 2, ch / 2), h - ch / 2)
        return (0, cy - ch / 2, w, cy + ch / 2)
    ch2 = min(h, need, ch * 1.28)                 # at most ~22% blurred on the sides
    cy = min(max((top + bot) / 2, ch2 / 2), h - ch2 / 2)
    return (0, cy - ch2 / 2, w, cy + ch2 / 2)

def room_plate(i, crop, pad=1.10):
    """A frame-shaped plate (pad x the frame) with the crop fitted in; sides filled with a blurred, darker copy."""
    path = os.path.join(PLATES, f'room_{i}.png')
    PW, PH = int(W * pad), int(H * pad)
    if not os.path.exists(path):
        img = cv2.imread(os.path.join(FULL, f'{i}.jpg'))
        img = apply_grade(img, grade_luts(img))
        x0, y0, x1, y1 = [int(round(v)) for v in crop]
        c = img[y0:y1, x0:x1]
        k = min(PW / c.shape[1], PH / c.shape[0])
        fg = cv2.resize(c, (int(c.shape[1] * k), int(c.shape[0] * k)), interpolation=cv2.INTER_AREA)
        if fg.shape[1] < PW - 2:
            kb = PW / c.shape[1]
            bg = cv2.resize(c, (PW, int(c.shape[0] * kb)), interpolation=cv2.INTER_AREA)
            yb = (bg.shape[0] - PH) // 2; bg = bg[yb:yb + PH]
            bg = cv2.GaussianBlur(bg, (0, 0), 38)
            bg = (bg.astype(np.float32) * 0.55).astype(np.uint8)
            out = bg.copy(); xo = (PW - fg.shape[1]) // 2
            out[:, xo:xo + fg.shape[1]] = fg[:PH]
            # soft 24 px blend at the seams
            for side in (xo, xo + fg.shape[1]):
                a0, a1 = max(side - 24, 0), min(side + 24, PW)
                ramp = np.linspace(0, 1, a1 - a0)[None, :, None]
                if side == xo: out[:, a0:a1] = (bg[:, a0:a1] * (1 - ramp) + out[:, a0:a1] * ramp).astype(np.uint8)
                else: out[:, a0:a1] = (out[:, a0:a1] * (1 - ramp) + bg[:, a0:a1] * ramp).astype(np.uint8)
        else:
            yo = (fg.shape[0] - PH) // 2; out = fg[yo:yo + PH, :PW]
        cv2.imwrite(path, out, [cv2.IMWRITE_PNG_COMPRESSION, 1])
        json.dump({'q': 1.0}, open(path + '.json', 'w'))
    return path, (PW, PH)

def room_shot(i, start, end, push=(1.0, 1.06), crop=None, anchor=None):
    crop = crop or room_crop(i)
    path, (PW, PH) = room_plate(i, crop)
    a = anchor or (PW / 2, PH / 2)
    sh = Still(f'room_{i}', start, end, a, (W / 2 + (a[0] - PW / 2) / 1.10, H / 2 + (a[1] - PH / 2) / 1.10),
               push[0] / 1.10, push[1] / 1.10, luts=[np.arange(256, dtype=np.uint8)] * 3)
    sh.src = path; sh.size = (PW, PH)
    return sh

# ---------------------------------------------------------------- layered shots: columns, grid, prints
def graded_crop(i, box, out_w, out_h):
    """A graded crop of photo i (box in full pixels) resized to out_w x out_h, cached."""
    key = f'crop_{i}_{int(box[0])}_{int(box[1])}_{int(box[2])}_{int(box[3])}_{out_w}x{out_h}'
    path = os.path.join(PLATES, key + '.png')
    if os.path.exists(path): return cv2.imread(path)
    img = cv2.imread(os.path.join(FULL, f'{i}.jpg'))
    luts = grade_luts(img)
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, img.shape[1]), min(y1, img.shape[0])
    c = cv2.resize(img[y0:y1, x0:x1], (out_w, out_h), interpolation=cv2.INTER_AREA)
    c = apply_grade(c, luts)
    cv2.imwrite(path, c, [cv2.IMWRITE_PNG_COMPRESSION, 1])
    return c

def box_around(i, aspect, cx=None, cy=None, min_w=None, faces_pad=0.08):
    """The smallest box of this aspect (w/h) holding every face (with room for bodies), inside the photo."""
    w, h = fullsize(i); fs = faces_of(i)
    if fs:
        x0 = min(f[0] for f in fs) - faces_pad * w; x1 = max(f[0] + f[2] for f in fs) + faces_pad * w
        y0 = min(f[1] for f in fs) - 0.10 * h; y1 = max(f[1] + f[3] for f in fs) + 0.28 * h
    else:
        x0, x1, y0, y1 = 0.2 * w, 0.8 * w, 0.25 * h, 0.8 * h
    bw, bh = x1 - x0, y1 - y0
    if min_w: bw = max(bw, min_w)
    if bw / bh < aspect: bw = bh * aspect
    else: bh = bw / aspect
    if bw > w: bw = w; bh = bw / aspect
    if bh > h: bh = h; bw = bh * aspect
    mx = (x0 + x1) / 2 if cx is None else cx; my = (y0 + y1) / 2 if cy is None else cy
    mx = min(max(mx, bw / 2), w - bw / 2); my = min(max(my, bh / 2), h - bh / 2)
    return (mx - bw / 2, my - bh / 2, mx + bw / 2, my + bh / 2)

class Layered:
    """A background plus image layers, each placed per frame by anim(f) -> (cx, cy, scale, rot_deg, alpha)."""
    def __init__(self, start, end, background):
        self.start, self.end, self.bg, self.layers = start, end, background, []
    def add(self, img, anim, border=0, shadow=0.0):
        if border:
            img = cv2.copyMakeBorder(img, border, border, border, border, cv2.BORDER_CONSTANT, value=(245, 245, 242))
        self.layers.append((img, anim, shadow)); return self
    def render(self, f):
        out = self.bg(f).astype(np.float32)
        for img, anim, shadow in self.layers:
            r = anim(f)
            if r is None: continue
            cx, cy, sc, rot, al = r
            if al <= 0.001: continue
            h, w = img.shape[:2]
            M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, sc)
            M[0, 2] += cx - w / 2; M[1, 2] += cy - h / 2
            mask = cv2.warpAffine(np.full((h, w), 255, np.uint8), M, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32) / 255 * al
            if shadow:
                Ms = M.copy(); Ms[0, 2] += 10; Ms[1, 2] += 16
                sm = cv2.warpAffine(np.full((h, w), 255, np.uint8), Ms, (W, H)).astype(np.float32) / 255
                sm = cv2.GaussianBlur(sm, (0, 0), 18) * shadow * al
                out *= (1 - sm)[:, :, None]
            lay = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC if sc > 0.95 else cv2.INTER_LINEAR).astype(np.float32)
            out = out * (1 - mask[:, :, None]) + lay * mask[:, :, None]
        return np.clip(out, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- burst alignment
def align(ref, ids, cache=None):
    """Similarity transforms (2x3) that put each photo of a burst on its reference photo's pixels."""
    cache = cache or os.path.join(ROOT, 'work/align.json')
    data = json.load(open(cache)) if os.path.exists(cache) else {}
    out = {}
    orb = cv2.ORB_create(6000)
    rimg = cv2.imread(os.path.join(FULL, f'{ref}.jpg'), cv2.IMREAD_REDUCED_GRAYSCALE_4)
    rk, rd = orb.detectAndCompute(rimg, None)
    for i in ids:
        key = f'{i}->{ref}'
        if key in data: out[i] = np.array(data[key]); continue
        if i == ref: M = np.array([[1, 0, 0], [0, 1, 0]], float)
        else:
            img = cv2.imread(os.path.join(FULL, f'{i}.jpg'), cv2.IMREAD_REDUCED_GRAYSCALE_4)
            k, d = orb.detectAndCompute(img, None)
            bf = cv2.BFMatcher(cv2.NORM_HAMMING)
            ms = [] if d is None or rd is None else [p[0] for p in bf.knnMatch(d, rd, k=2) if len(p) == 2 and p[0].distance < 0.75 * p[1].distance]
            if d is None or rd is None or len(ms) < 25:
                A, inl = None, None
            else:
                src = np.float32([k[m.queryIdx].pt for m in ms]); dst = np.float32([rk[m.trainIdx].pt for m in ms])
                A, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=4)
            if A is None or inl.sum() < 25 or (inl.sum() < 60 and abs(math.hypot(A[0,0],A[1,0]) - 1) > 0.05):
                print('WARN weak alignment', key, 0 if inl is None else int(inl.sum())); A = np.array([[1, 0, 0], [0, 1, 0]], float)
            else:
                print('aligned', key, 'inliers', int(inl.sum()), 'scale %.3f' % math.hypot(A[0, 0], A[1, 0]))
            M = A.copy(); M[:, 2] *= 4      # quarter-size estimate -> full size
        data[key] = M.tolist(); out[i] = M
    json.dump(data, open(cache, 'w'), indent=1)
    return out


# ---------------------------------------------------------------- render
_noise = None
def grain(img, f, sigma=2.4):
    global _noise
    if _noise is None:
        rng = np.random.default_rng(7)
        _noise = [rng.normal(0, sigma, (H, W)).astype(np.float32) for _ in range(6)]
    return np.clip(img.astype(np.float32) + _noise[f % 6][:, :, None], 0, 255).astype(np.uint8)

def frame_at(shots, f, film_grain=True):
    for sh in shots:
        if sh.start <= f < sh.end:
            img = sh.render(f)
            if img.shape[:2] != (H, W): img = cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA)
            return grain(img, f) if film_grain and not getattr(sh, 'no_grain', False) else img
    return np.zeros((H, W, 3), np.uint8)

def render(shots, out, end, start=0, film_grain=True, post=None):
    """Frames start..end-1 to an H.264 file. post(img, f) can add a flash or anything frame-wide."""
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14',
                          '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
                          '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                          '-x264-params', 'colorprim=bt709:transfer=bt709:colormatrix=bt709',
                          '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for f in range(start, end):
        img = frame_at(shots, f, film_grain)
        if post: img = post(img, f)
        p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait()

def stills(shots, frames, outdir, film_grain=True):
    os.makedirs(outdir, exist_ok=True)
    for f in frames:
        cv2.imwrite(os.path.join(outdir, f'{f:04d}.jpg'), frame_at(shots, f, film_grain), [cv2.IMWRITE_JPEG_QUALITY, 92])
