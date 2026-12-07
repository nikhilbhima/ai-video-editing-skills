"""recap: the event-recap moves (poster push-in, logo cards, bursts, side-by-side pairs, the grid of
everyone, prints falling, the group photo hold), built on photofilm.py from the video-core skill
(../video-core/scripts/photofilm.py, relative to this skill's folder).

Import it from the film's own script; it puts video-core's scripts on the path itself:

    import os, sys
    sys.path.insert(0, '<this skill>/scripts')
    import recap as rc
    pf = rc.pf                                   # the photofilm engine
    pf.configure(FILM)                           # reads FILM/work/full/<id>.jpg and FILM/work/eyes.txt
    clock = rc.Clock(bpm=120.0, drop=4.0)        # from beatgrid.py on the final music file
    kf = clock.kf                                # kf(j): the frame of beat j counted from the drop

Every function returns photofilm shots (or a list of them). Shots are given in time order, never
overlapping; photofilm draws the first shot whose [start, end) holds the frame. Photos are ids
(work/full/<id>.jpg); positions and sizes are in frame pixels unless a docstring says otherwise.
Shots from push_into, burst, grid and prints carry `.hits`: the frames where a sound belongs (the
cut out of the push, each burst photo, each tile, each print touching down), so the film script can
write the sound timeline from the same numbers as the picture.
Needs: python3, numpy, opencv-python, ffmpeg (through photofilm).
"""
import os
import random
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "video-core", "scripts"))
import photofilm as pf  # noqa: E402


class Clock:
    """Film time in beats counted from the drop, so adding bars to the music only moves shots."""

    def __init__(self, bpm, drop, fps=None):
        self.bpm, self.drop, self.fps = bpm, drop, fps or pf.FPS
        self.beat = 60.0 / bpm

    def kf(self, j):
        """The frame of beat j from the drop (negative for the intro; 0.5 = an eighth note later)."""
        return round((self.drop + j * self.beat) * self.fps)

    def frames(self, beats):
        """How many frames a number of beats lasts (not rounded)."""
        return beats * self.beat * self.fps


def black():
    return np.zeros((pf.H, pf.W, 3), np.uint8)


def last_frame(shots, f):
    """The frame just before f, ungrained: the ground a pair or the grid slides in over."""
    return pf.frame_at(shots, f - 1, film_grain=False)


# ---------------------------------------------------------------- logo cards
def logo_card(path, width, ground=(0, 0, 0)):
    """The logo (a PNG, transparency kept) centred on a plain frame. Returns (image, box), box being
    (x, y, w, h) of the logo in the frame: the target the poster's wordmark lands on."""
    logo = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    k = width / logo.shape[1]
    logo = cv2.resize(logo, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    a = logo[:, :, 3:4] / 255.0 if logo.ndim == 3 and logo.shape[2] == 4 else 1.0
    x0, y0 = (pf.W - logo.shape[1]) // 2, (pf.H - logo.shape[0]) // 2
    out = np.zeros((pf.H, pf.W, 3), np.float32) + np.array(ground, np.float32)
    region = out[y0:y0 + logo.shape[0], x0:x0 + logo.shape[1]]
    out[y0:y0 + logo.shape[0], x0:x0 + logo.shape[1]] = logo[:, :, :3] * a + region * (1 - a)
    return out.astype(np.uint8), (x0, y0, logo.shape[1], logo.shape[0])


def card(img, start, end):
    """A still frame (a logo card) with no film grain, so its black stays black."""
    sh = pf.Layered(start, end, lambda f: img)
    sh.no_grain = True
    return sh


# ---------------------------------------------------------------- the poster push-in
def push_into(pid, wordmark, target, start, end, blur_frames=6):
    """Push into the event's poster about one fixed point, accelerating, so its wordmark (x, y, w, h in
    the poster's full-size pixels) lands exactly on target (x, y, w, h in the frame) on the last frame.
    The first frame shows the whole poster filling the frame. Motion blur on the last blur_frames."""
    pw, ph = pf.fullsize(pid)
    s0 = max(pf.W / pw, pf.H / ph)
    t0 = np.array([pf.W / 2, pf.H / 2]) - s0 * np.array([pw / 2, ph / 2])
    x, y, w, h = wordmark
    X, Y, Wd, Hd = target
    s1 = Wd / w
    t1 = np.array([X + Wd / 2, Y + Hd / 2]) - s1 * np.array([x + w / 2, y + h / 2])
    if abs(s1 - s0) < 1e-6:
        raise ValueError("the wordmark is already at the card's size: nothing to push into")
    q = (t0 - t1) / (s1 - s0)          # the poster point that never moves
    p = t0 + s0 * q                    # where it sits in the frame
    sh = pf.Still(pid, start, end, a=tuple(q), at=tuple(p), s0=s0, s1=s1, ease=pf.ease_in,
                  size=(pw, ph), blur=lambda f: 5 if f >= end - blur_frames else 1)
    sh.hits = [end]
    return sh


# ---------------------------------------------------------------- one photo, full frame
def full(pid, start, end, push=1.05, ax=0.5, ay=0.45):
    """A photo filling the frame around (ax, ay) (fractions of the photo), pushing in slowly."""
    w, h = pf.fullsize(pid)
    s = max(pf.W / w, pf.H / h)
    return pf.fit(pf.Still(pid, start, end, a=(w * ax, h * ay), at=(pf.W / 2, pf.H / 2), s0=s, s1=s * push,
                           size=(w, h)))


# ---------------------------------------------------------------- bursts as stop-motion
def burst(ids, start, step, ax=0.5, ay=0.5):
    """Consecutive photos from one spot, aligned on the first (pf.align, ORB + RANSAC), one every `step`
    frames (an eighth note: clock.frames(0.5)), all graded like the first, all at one zoom: the
    smallest at which every aligned photo still fills the frame. Look at the printed scales: a photo
    taken zoomed in (scale far from 1) belongs in a burst of its own (a punch-in on the beat)."""
    M = pf.align(ids[0], ids)
    rw, rh = pf.fullsize(ids[0])
    luts = pf.grade_luts(cv2.imread(os.path.join(pf.FULL, f"{ids[0]}.jpg")))
    shots = [pf.Still(i, start + round(k * step), start + round((k + 1) * step), a=(rw * ax, rh * ay),
                      at=(pf.W / 2, pf.H / 2), s0=max(pf.W / rw, pf.H / rh), size=(rw, rh),
                      warp=M[i], ref=ids[0], luts=luts)
             for k, i in enumerate(ids)]

    def filled(st, i, s):
        a = np.linalg.inv(np.vstack([st.matrix(st.start, s), [0, 0, 1]]))
        b = np.linalg.inv(np.vstack([M[i], [0, 0, 1]]))
        sw, sh = pf.fullsize(i)
        for X, Y in [(0, 0), (pf.W, 0), (0, pf.H), (pf.W, pf.H)]:
            r = a @ [X, Y, 1]
            x, y, _ = b @ r
            if not (0 <= r[0] <= rw and 0 <= r[1] <= rh and 0 <= x <= sw and 0 <= y <= sh):
                return False
        return True

    s = shots[0].s0
    for _ in range(200):
        if all(filled(st, i, s) for st, i in zip(shots, ids)):
            break
        s *= 1.01
    else:
        print("WARN burst never fills the frame; drop the photo that moved most", ids)
    for st in shots:
        st.s0 = st.s1 = s
        st.hits = [st.start]
    return shots


# ---------------------------------------------------------------- side-by-side pairs
def pair(i, j, start, end, ground, slide=8, gap=8, lag=2):
    """Two tall photos as halves: the left slides down from the top, the right up from the bottom `lag`
    frames later, each easing out over `slide` frames, then a slow opposite drift while they hold.
    ground: what shows before they cover it (last_frame of the previous shot; never black)."""
    hw, th = (pf.W - gap) // 2, int(pf.H * 1.05)
    tiles = [pf.graded_crop(k, pf.box_around(k, hw / th), hw, th) for k in (i, j)]
    sh = pf.Layered(start, end, lambda f: ground)
    for n, tile in enumerate(tiles):
        d = -1 if n == 0 else 1
        t0, cx = start + lag * n, hw / 2 + n * (hw + gap)

        def anim(f, t0=t0, d=d, cx=cx):
            u = min(max((f - t0) / slide, 0), 1)
            hold = (f - start) / max(end - start, 1)
            y = pf.H / 2 + d * th * (1 - pf.ease_out(u, 3)) - d * (th - pf.H) / 2 * (hold - 0.5)
            return (cx, y, 1.0, 0.0, 1.0 if f >= t0 else 0.0)
        sh.add(tile, anim)
    return sh


# ---------------------------------------------------------------- the grid of everyone
def grid(ids, symbol_path, start, end, ground_from, step, cols=5, rows=3, gap=8, fade=6, seed=7, shade=18):
    """Every team as a tile (cols x rows minus the centre cell, so len(ids) must be cols * rows - 1),
    each cropped on its standing presenters, popping in one every `step` frames (a sixteenth:
    clock.frames(0.25)) in a shuffled order; the brand's symbol alone lands in the centre tile last.
    The dark ground fades in from ground_from (last_frame of the previous shot) over `fade` frames."""
    cells = [(c, r) for r in range(rows) for c in range(cols) if (c, r) != (cols // 2, rows // 2)]
    if len(ids) != len(cells):
        raise ValueError(f"a {cols} x {rows} grid holds {len(cells)} tiles around the symbol, got {len(ids)} ids")
    tw, th = (pf.W - gap * (cols + 1)) // cols, (pf.H - gap * (rows + 1)) // rows
    ground = np.full((pf.H, pf.W, 3), shade, np.uint8)

    def bg(f):
        u = min(max((f - start) / fade, 0), 1)
        return (ground_from * (1 - u) + ground * u).astype(np.uint8)
    sh = pf.Layered(start, end, bg)

    def popper(t0, cx, cy):
        def anim(f):
            if f < t0:
                return None
            u = min((f - t0) / 4, 1)
            return (cx, cy, 0.86 + 0.14 * pf.ease_out(u), 0.0, min((f - t0 + 1) / 3, 1))
        return anim

    order = list(range(len(ids)))
    random.Random(seed).shuffle(order)
    sh.hits = []
    for n, k in enumerate(order):
        i, (c, r) = ids[k], cells[k]
        tile = pf.graded_crop(i, pf.box_around(i, tw / th), tw, th)
        cx, cy = gap + c * (tw + gap) + tw / 2, gap + r * (th + gap) + th / 2
        sh.hits.append(start + fade + round(n * step))
        sh.add(tile, popper(sh.hits[-1], cx, cy))

    sym = cv2.imread(symbol_path, cv2.IMREAD_UNCHANGED)
    k = min(tw, th) * 0.6 / max(sym.shape[:2])
    sym = cv2.resize(sym, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    a = sym[:, :, 3:4] / 255.0 if sym.ndim == 3 and sym.shape[2] == 4 else 1.0
    centre = np.full((th, tw, 3), shade, np.float32)
    y0, x0 = (th - sym.shape[0]) // 2, (tw - sym.shape[1]) // 2
    centre[y0:y0 + sym.shape[0], x0:x0 + sym.shape[1]] = sym[:, :, :3] * a + shade * (1 - a)
    c, r = cols // 2, rows // 2
    sh.hits.append(start + fade + round(len(ids) * step))
    sh.add(centre.astype(np.uint8), popper(sh.hits[-1], gap + c * (tw + gap) + tw / 2,
                                           gap + r * (th + gap) + th / 2))
    return sh


# ---------------------------------------------------------------- prints falling
def full_frame(pid):
    """A graded, frame-sized crop of a photo around all its faces: the group photo's last framing."""
    return pf.graded_crop(pid, pf.box_around(pid, pf.W / pf.H), pf.W, pf.H)


def prints(ids, last, room_id, start, end, step, size=(720, 480), spread=(420, 200), tilt=7, border=16,
           shadow=0.55, seed=3):
    """The day's best photos as bordered prints dropping one every `step` frames (a beat) onto a
    blurred, darkened photo of the room: each lands from 1.22x to 1.0 and settles. `last` (an image the
    size of the frame, usually full_frame(group_id)) lands after them and then opens to fill the
    frame, border off the edges, ending exactly on hold(last, ...)'s first frame."""
    room = pf.graded_crop(room_id, pf.box_around(room_id, pf.W / pf.H), pf.W, pf.H)
    bg = (cv2.GaussianBlur(room, (0, 0), 24) * 0.45).astype(np.uint8)
    sh = pf.Layered(start, end, lambda f: bg)
    rnd = random.Random(seed)
    step_f = round(step)

    def drop(t0, cx, cy, rot, base=1.0):
        def anim(f):
            if f < t0:
                return None
            u = min((f - t0) / 6, 1)
            s = 1.22 - 0.22 * pf.ease_out(u, 3)
            if f >= t0 + 6:
                s *= 1 - 0.015 * np.sin(min((f - t0 - 6) / 6, 1) * np.pi)
            return (cx, cy, s * base, rot, 1.0)
        return anim

    sh.hits = [start + n * step_f + 3 for n in range(len(ids) + 1)]   # the frame each print touches down
    for n, i in enumerate(ids):
        img = pf.graded_crop(i, pf.box_around(i, size[0] / size[1]), size[0], size[1])
        sh.add(img, drop(start + n * step_f, pf.W / 2 + rnd.uniform(-spread[0], spread[0]),
                         pf.H / 2 + rnd.uniform(-spread[1], spread[1]), rnd.uniform(-tilt, tilt)),
               border=border, shadow=shadow)

    t0, rot, s_print = start + len(ids) * step_f, rnd.uniform(-4, 4), size[0] / pf.W
    lands = drop(t0, pf.W / 2, pf.H / 2, rot, s_print)

    def open_up(f):
        if f < t0 + step_f:
            return lands(f)
        u = min((f - t0 - step_f) / max(end - 1 - t0 - step_f, 1), 1)
        e = pf.smooth(u)
        return (pf.W / 2, pf.H / 2, s_print * (1 / s_print) ** e, rot * (1 - e), 1.0)
    sh.add(last, open_up, border=border, shadow=shadow)
    return sh


def hold(img, start, end, push=1.04):
    """A frame-sized image held full screen, pushing in slowly (the group photo after the prints)."""
    sh = pf.Layered(start, end, lambda f: black())
    sh.add(img, lambda f: (pf.W / 2, pf.H / 2, push ** ((f - start) / max(end - start - 1, 1)), 0.0, 1.0))
    return sh
