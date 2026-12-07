#!/usr/bin/env python3
"""A before-and-after for a stakeholder, in one command: the original footage cut on the edit's own
clock (the same edit list, so both panels say the same line at the same moment) with one fixed 9:16
zoom and crop for the whole clip and nothing else, beside the finished vertical cut at the same size.
Landscape 1920x1080 for a meeting screen, one word over each panel (Original, Edit), the finished
cut's sound only (the original is muted). No browser or Remotion needed. Keep the labels to those two
words: sub-labels and a note under the panels ("one zoom, no edits", "vertical cut for social")
read as machine-made to a marketing team. With no --note the panels sit centred on the screen.

The edit list is JSON: {"pieces": [{"src": 739.83, "dur": 1.936, "at": 0.0}, ...]} in seconds. Each
piece plays the source from src for dur, starting at `at` on the edit's clock (pads that run the
source on are pieces too). Past the last piece the original holds its last frame: the edit's own tail
(an end card over a held frame) uses no new footage, and an upload's outro cut to 9:16 would only show
half a logo.

Usage:
  python3 scripts/compare.py --source talk.mp4 --edl edit/edl.json --edit out/final.mp4 --out out/side.mp4 \\
      --box 896,0,607.5,1080 --font Medium.otf
  python3 scripts/compare.py ... --still 33.2 --out check.png      (one frame, to check the layout)
options:
  --box x,y,w,h      the fixed crop in source pixels (9:16). About as tight as the edit's usual framing,
                     centred on the speaker's median face x over the clip; nothing follows them. One plain
                     zoom and crop, no other change, or the comparison is not fair
  --font, --font-text  a .ttf, .otf or .woff2 for the labels and for the note (default: Helvetica)
  --left, --right    the labels (default Original, Edit); "Title|sub" adds a grey sub-label
  --note "a|b"       optional lines under the panels; leave it out
  --glow R,G,B       the faint glow low on the right of the dark background (default a neutral grey;
                     pass the brand's colour to tint it)
  --matrix bt709     the source's colour matrix when its file has no tag (HD footage is bt709)
  --crf 14
  --still T          write one frame at T seconds as a PNG to --out instead (check the layout first)

Needs: python3, numpy, Pillow, ffmpeg and ffprobe.
"""
import argparse, json, math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
PH = 840; PW = round(PH * 9 / 16)  # each panel, 9:16
GAP, TOP, RADIUS = 120, 110, 18
LX = (W - 2 * PW - GAP) // 2; RX = LX + PW + GAP


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=r_frame_rate,color_space:format=duration,start_time", "-of", "json", path],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout); s = d["streams"][0]
    n, m = map(int, s["r_frame_rate"].split("/"))
    return n / m, float(d["format"]["duration"]), float(d["format"].get("start_time", 0) or 0), s.get("color_space")


def font(path, size):
    for p in ([path] if path else []) + ["/System/Library/Fonts/Helvetica.ttc", "/System/Library/Fonts/Supplemental/Arial.ttf"]:
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            continue
    return ImageFont.load_default()


def background(a):
    """a dark charcoal-to-black diagonal, a faint glow low on the right (--glow); fine grain against banding"""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    ang = math.radians(160); dx, dy = math.sin(ang), -math.cos(ang)
    length = abs(W * dx) + abs(H * dy)
    p = ((x - W / 2) * dx + (y - H / 2) * dy) / length + 0.5
    stops = [(0, (20, 20, 22)), (0.45, (5, 5, 6)), (0.8, (0, 0, 0)), (1, (0, 0, 0))]
    img = np.zeros((H, W, 3), np.float32)
    for c in range(3):
        img[..., c] = np.interp(p, [s[0] for s in stops], [s[1][c] for s in stops])
    r = np.sqrt(((x - 0.7 * W) / (0.6 * W)) ** 2 + ((y - H) / (0.5 * H)) ** 2)
    glow = (0.18 * np.clip(1 - r / 0.7, 0, 1))[..., None]
    img = img * (1 - glow) + np.array([float(v) for v in a.glow.split(",")], np.float32) * glow
    img += np.random.default_rng(7).uniform(-0.6, 0.6, img.shape)
    im = Image.fromarray(np.clip(img + 0.5, 0, 255).astype(np.uint8))

    over = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(over)
    big, small, note = font(a.font, 34), font(a.font_text or a.font, 21), font(a.font_text or a.font, 21)
    for x0, label in ((LX, a.left), (RX, a.right)):
        d.rounded_rectangle((x0 - 1, TOP - 1, x0 + PW, TOP + PH), RADIUS + 1, outline=(255, 255, 255, 31), width=1)
        title, _, sub = label.partition("|")
        base = TOP - 24
        d.text((x0, base), title, font=big, fill=(255, 255, 255, 255), anchor="ls")
        if sub:
            d.text((x0 + d.textlength(title, font=big) + 14, base), sub, font=small, fill=(138, 138, 138, 255), anchor="ls")
    for i, line in enumerate(a.note.split("|") if a.note else []):
        d.text((W / 2, TOP + PH + 28 + 30 * i + 21), line, font=note, fill=(138, 138, 138, 255), anchor="ms")
    im = Image.alpha_composite(im.convert("RGBA"), over).convert("RGB")
    return np.asarray(im).astype(np.float32)


def corner_mask():
    """1 inside the panel's rounded rectangle, antialiased corners"""
    s = 4
    m = Image.new("L", (PW * s, PH * s), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, PW * s - 1, PH * s - 1), RADIUS * s, fill=255)
    return (np.asarray(m.resize((PW, PH), Image.LANCZOS)).astype(np.float32) / 255)[..., None]


def reader(cmd, n_bytes):
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(n_bytes)
        if len(b) < n_bytes: break
        yield b
    p.stdout.close(); p.wait()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k in ("source", "edl", "edit", "out", "box"): ap.add_argument("--" + k, required=True)
    ap.add_argument("--left", default="Original")
    ap.add_argument("--right", default="Edit")
    ap.add_argument("--note", default="")
    ap.add_argument("--font"); ap.add_argument("--font-text")
    ap.add_argument("--glow", default="96,96,104")
    ap.add_argument("--matrix", default="bt709")
    ap.add_argument("--crf", type=int, default=14)
    ap.add_argument("--still", type=float)
    a = ap.parse_args()
    global TOP
    if not a.note: TOP = 145  # labels + panels centred when nothing sits under them

    bx, by, bw, bh = map(float, a.box.split(","))
    if abs(bw / bh - 9 / 16) > 0.01: sys.exit(f"--box must be 9:16 (got {bw:.1f}x{bh:.1f})")
    fps_src, _, start, cs = probe(a.source)
    fps, dur, _, _ = probe(a.edit)
    if abs(start) > 1e-3: sys.exit(f"the source starts at {start} s; trim it to start at 0 first")
    edl = json.load(open(a.edl)); pieces = edl["pieces"]
    total = round(dur * fps)

    # which source frame each output frame shows (the same arithmetic as the edit's own plate)
    plan = []
    for k in range(total):
        T = k / fps
        p = next((p for p in pieces if p["at"] <= T + 1e-9 < p["at"] + p["dur"]), None)
        if p is None:  # past the edit list: hold its last frame
            p = pieces[-1]; T = p["at"] + p["dur"] - 1e-3
        plan.append((pieces.index(p), int((p["src"] + T - p["at"]) * fps_src + 1e-6)))

    bg = background(a); mask = corner_mask()
    if a.still is not None:
        k = min(round(a.still * fps), total - 1); i = plan[k][1]
        grab = lambda path, t, vf: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.6f}", "-i", path, "-frames:v", "1", "-vf", vf,
                                                                  "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout,
                                                  np.uint8)[:PW * PH * 3].reshape(PH, PW, 3).astype(np.float32)
        f = bg.copy()
        crop = f"crop={bw:.2f}:{bh:.2f}:{bx:.2f}:{by:.2f},scale={PW}:{PH}:flags=lanczos" + ("" if cs else f":in_color_matrix={a.matrix}")
        for x0, img in ((LX, grab(a.source, (i - 0.5) / fps_src, crop)), (RX, grab(a.edit, (k - 0.5) / fps, f"scale={PW}:{PH}:flags=lanczos"))):
            f[TOP:TOP + PH, x0:x0 + PW] = img * mask + f[TOP:TOP + PH, x0:x0 + PW] * (1 - mask)
        Image.fromarray(np.clip(f + 0.5, 0, 255).astype(np.uint8)).save(a.out); print(a.out); return
    vf = f"crop={bw:.2f}:{bh:.2f}:{bx:.2f}:{by:.2f},scale={PW}:{PH}:flags=lanczos" + ("" if cs else f":in_color_matrix={a.matrix}")
    size = PW * PH * 3
    edit = reader(["ffmpeg", "-v", "error", "-i", a.edit, "-vf", f"scale={PW}:{PH}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], size)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                            "-i", a.edit, "-map", "0:v", "-map", "1:a?", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
                            "-c:v", "libx264", "-crf", str(a.crf), "-preset", "slow", "-colorspace", "bt709", "-color_primaries", "bt709",
                            "-color_trc", "bt709", "-c:a", "copy", "-shortest", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    k = 0
    while k < total:
        j = plan[k][0]; run_end = k
        while run_end < total and plan[run_end][0] == j: run_end += 1
        i0, i1 = plan[k][1], max(i for _, i in plan[k:run_end])
        src = list(reader(["ffmpeg", "-v", "error", "-ss", f"{(i0 - 0.5) / fps_src:.6f}", "-i", a.source, "-frames:v", str(i1 - i0 + 1),
                           "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], size))
        for kk in range(k, run_end):
            o = np.frombuffer(src[min(plan[kk][1] - i0, len(src) - 1)], np.uint8).reshape(PH, PW, 3).astype(np.float32)
            e = np.frombuffer(next(edit), np.uint8).reshape(PH, PW, 3).astype(np.float32)
            f = bg.copy()
            for x0, img in ((LX, o), (RX, e)):
                f[TOP:TOP + PH, x0:x0 + PW] = img * mask + f[TOP:TOP + PH, x0:x0 + PW] * (1 - mask)
            enc.stdin.write(np.clip(f + 0.5, 0, 255).astype(np.uint8).tobytes())
        k = run_end
    enc.stdin.close(); enc.wait()
    print(f"{a.out}: {total} frames, {total / fps:.2f} s, original crop {bw:.0f}x{bh:.0f} at ({bx:.0f}, {by:.0f})")


if __name__ == "__main__":
    main()
