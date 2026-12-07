#!/usr/bin/env python3
"""Turn a clip or a still into a two-color dithered print: the blue-dot, halftone look of
"edit" accounts on X. Every pixel becomes one of two brand colors, laid out in a dot pattern.

  python3 dither.py in.mp4 out/in-dither.mp4 --dark "#1a3cff" --light "#f4f4ef"
  python3 dither.py photo.jpg out/photo-dither.png --size 320          (bigger dots)
  python3 dither.py photo.jpg out/photo-print.png --pattern atkinson   (print grain, stills)
  options: --size 480  --pattern bayer  --matrix 8  --contrast 1.3  --brightness 0
           --gamma 1  --invert  --start 0  --length 0 (0 = to the end)

--size is how many dots across. The result is scaled back up by a whole number with hard
pixels, so pick a size that divides the width: for 1920 wide, 320 = bold, 480 = classic,
640 = fine, 960 = very fine.

--pattern bayer (the default) is an ordered grid: a pixel only flips when the picture under
it changes, so video holds still. --matrix sets its texture: 2 = coarse checker, 8 = classic
cross-hatch, 16 = finest tones. Error-diffusion patterns (floyd_steinberg, atkinson, sierra2,
burkes) look more like newsprint but crawl from frame to frame; use them for stills.

Dark footage turns into a flat block of the dark color. Lift it with --brightness 0.1 to 0.2
or --gamma 1.4 before reaching for more contrast. Audio is copied untouched. Images in, PNG out.
Needs: python3 with numpy, ffmpeg.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

DIFFUSION = ["floyd_steinberg", "atkinson", "sierra2", "sierra2_4a", "sierra3", "burkes"]
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}


def ff(args):
    try:
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", *args], capture_output=True, text=True)
    except FileNotFoundError:
        sys.exit("ffmpeg is not on PATH. Run scripts/doctor.mjs.")
    if r.returncode:
        sys.exit("ffmpeg failed:\n" + r.stderr[-800:])


def rgb(hexstr):
    m = re.fullmatch(r"#?([0-9a-fA-F]{6})", hexstr.strip())
    if not m:
        sys.exit(f"not a hex color: {hexstr} (use #rrggbb)")
    h = m.group(1)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height,avg_frame_rate", "-of", "json", path], capture_output=True, text=True)
    try:
        st = json.loads(r.stdout)["streams"][0]
        return int(st["width"]), int(st["height"]), st.get("avg_frame_rate") or "30/1"
    except (ValueError, KeyError, IndexError, TypeError):
        sys.exit(f"ffprobe could not read {path}")


def bayer(n):
    m = np.array([[0, 2], [3, 1]])
    while m.shape[0] < n:
        m = np.block([[4 * m, 4 * m + 2], [4 * m + 3, 4 * m + 1]])
    return (m + 0.5) / (n * n) * 255.0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--dark", default="#111111", help="color for the shadows (default #111111)")
    ap.add_argument("--light", default="#f5f5f0", help="color for the highlights (default #f5f5f0)")
    ap.add_argument("--size", type=int, default=480, help="dots across (default 480)")
    ap.add_argument("--pattern", choices=["bayer", *DIFFUSION], default="bayer")
    ap.add_argument("--matrix", type=int, choices=[2, 4, 8, 16], default=8, help="bayer grid size (default 8)")
    ap.add_argument("--contrast", type=float, default=1.3, help="before dithering (default 1.3)")
    ap.add_argument("--brightness", type=float, default=0.0, help="-1 to 1, before dithering")
    ap.add_argument("--gamma", type=float, default=1.0, help="above 1 opens up shadows")
    ap.add_argument("--invert", action="store_true", help="swap which tone gets the dark color")
    ap.add_argument("--start", type=float, default=0.0, help="video: start at this second")
    ap.add_argument("--length", type=float, default=0.0, help="video: seconds to keep (0 = to the end)")
    a = ap.parse_args()

    if not os.path.exists(a.src):
        sys.exit(f"no such file: {a.src}")
    dark, light = rgb(a.dark), rgb(a.light)
    if a.invert:
        dark, light = light, dark
    is_image = os.path.splitext(a.src)[1].lower() in IMAGE_EXT
    src_w, src_h, fps = probe(a.src)
    size = min(a.size, src_w)
    w, h = size, max(2, round(src_h * size / src_w / 2) * 2)
    k = max(1, round(src_w / size))
    if src_w != size * k:
        print(f"note: {src_w} is not a multiple of {size}; output will be {size * k} wide")

    pre = f"scale={w}:{h}:flags=area,eq=contrast={a.contrast}:brightness={a.brightness}:gamma={a.gamma},format=gray"
    lut = ":".join(f"{ch}='if(lt(val\\,128)\\,{d}\\,{l})'" for ch, d, l in zip("rgb", dark, light))
    post = f"format=rgb24,scale=iw*{k}:ih*{k}:flags=neighbor,lutrgb={lut}"
    trim = [] if is_image else (["-ss", str(a.start)] if a.start else []) + (["-t", str(a.length)] if a.length else [])
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    out = (a.out if a.out.lower().endswith(".png") else os.path.splitext(a.out)[0] + ".png") if is_image else a.out
    # Input 1 is always the source again, read only for its audio.
    enc = (["-frames:v", "1", out] if is_image else
           ["-map", "1:a?", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-c:a", "copy", "-movflags", "+faststart", out])

    if a.pattern != "bayer":
        # Error diffusion: ffmpeg's paletteuse against a black/white palette (it needs 256 entries).
        with tempfile.TemporaryDirectory() as tmp:
            pal = os.path.join(tmp, "bw.png")
            ff(["-f", "lavfi", "-i", "color=c=black:s=16x8", "-f", "lavfi", "-i", "color=c=white:s=16x8",
                "-filter_complex", "[0][1]vstack,format=rgb24", "-frames:v", "1", pal])
            graph = f"[0:v]{pre},format=rgb24[s];[s][2:v]paletteuse=dither={a.pattern}[d];[d]{post}"
            if not is_image:
                graph += ",format=yuv420p"
            ff([*trim, "-i", a.src, *trim, "-i", a.src, "-i", pal, "-filter_complex", graph + "[v]", "-map", "[v]", *enc])
        print(f"wrote {out}  ({a.pattern}, {size} dots across, x{k})")
        return

    # Ordered (Bayer): exact threshold map in numpy, so the grid is stable across frames.
    t = np.tile(bayer(a.matrix), (h // a.matrix + 1, w // a.matrix + 1))[:h, :w]
    dec = subprocess.Popen(["ffmpeg", "-v", "error", *trim, "-i", a.src, "-vf", pre, "-f", "rawvideo",
                            "-pix_fmt", "gray", "pipe:1"], stdout=subprocess.PIPE)
    with tempfile.TemporaryFile() as err:
        encp = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray",
                                 "-s", f"{w}x{h}", "-r", fps, "-i", "pipe:0", *trim, "-i", a.src,
                                 "-filter_complex", f"[0:v]{post}[v]", "-map", "[v]", *enc],
                                stdin=subprocess.PIPE, stderr=err)
        frames, n = 0, w * h
        while True:
            buf = dec.stdout.read(n)
            if len(buf) < n:
                break
            g = np.frombuffer(buf, np.uint8).reshape(h, w)
            encp.stdin.write(np.where(g > t, 255, 0).astype(np.uint8).tobytes())
            frames += 1
            if is_image:
                break
        encp.stdin.close()
        dec.stdout.close()
        dec.wait()
        if encp.wait() or not frames:
            err.seek(0)
            sys.exit("ffmpeg failed:\n" + err.read().decode(errors="replace")[-800:])
    print(f"wrote {out}  (bayer {a.matrix}x{a.matrix}, {size} dots across, x{k}, {frames} frame{'s' * (frames != 1)})")


if __name__ == "__main__":
    main()
