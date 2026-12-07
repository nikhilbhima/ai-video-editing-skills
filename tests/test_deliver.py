#!/usr/bin/env python3
"""Checks for deliver.py on a small full-range clip, the kind Remotion renders (yuvj420p): the X and
site files come out in TV range, tagged so, with black lifted to 16 and white brought to 235. Run it
after changing deliver.py:

  python3 tests/test_deliver.py        (from the repo root)
"""
import os
import re
import subprocess
import sys
import tempfile

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "video-core", "scripts")
ok = True


def check(name, cond, detail):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name + ": " + detail)


def probe(path, key):
    return subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", f"stream={key}",
                           "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip()


def luma(path):
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", "signalstats,metadata=print:file=-",
                          "-frames:v", "1", "-f", "null", "-"], capture_output=True, text=True).stdout
    lo = re.search(r"YMIN=(\d+)", out)
    hi = re.search(r"YMAX=(\d+)", out)
    return int(lo.group(1)), int(hi.group(1))


with tempfile.TemporaryDirectory() as d:
    # half black, half white, encoded full range like a Remotion render, with AAC at 48 kHz
    src = os.path.join(d, "film-master.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=640x360:r=30:d=2",
                    "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=2",
                    "-vf", "drawbox=x=320:y=0:w=320:h=360:color=white:t=fill", "-c:v", "libx264", "-preset", "ultrafast",
                    "-pix_fmt", "yuvj420p", "-color_range", "pc", "-c:a", "aac", "-b:a", "256k", "-shortest", src], check=True)
    check("source is full range", probe(src, "color_range") == "pc", probe(src, "pix_fmt"))
    out = os.path.join(d, "deliver")
    r = subprocess.run([sys.executable, os.path.join(SCRIPTS, "deliver.py"), src, out, "--site-width", "320"],
                       capture_output=True, text=True)
    check("deliver runs", r.returncode == 0, r.stderr[-300:] or "ok")
    for f in ("film-x.mp4", "film-site.mp4"):
        p = os.path.join(out, f)
        rng, fmt = probe(p, "color_range"), probe(p, "pix_fmt")
        check(f"{f} tagged TV range", rng == "tv" and fmt == "yuv420p", f"{fmt}, {rng}")
        lo, hi = luma(p)
        check(f"{f} levels converted", 14 <= lo <= 18 and 232 <= hi <= 238, f"Y {lo} to {hi}")
    check("prints the range", "X file colour range: tv" in r.stdout, r.stdout.strip().splitlines()[-2] if r.stdout else "")

    # a file already in TV range is left at 16-235, not squeezed a second time
    tv = os.path.join(d, "tv-master.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(out, "film-x.mp4"), "-c", "copy", tv], check=True)
    out2 = os.path.join(d, "deliver2")
    r2 = subprocess.run([sys.executable, os.path.join(SCRIPTS, "deliver.py"), tv, out2, "--site-width", "320"],
                        capture_output=True, text=True)
    lo, hi = luma(os.path.join(out2, "tv-x.mp4"))
    check("TV range source kept", r2.returncode == 0 and 14 <= lo <= 18 and 232 <= hi <= 238 and "converted" not in r2.stdout,
          f"Y {lo} to {hi}")

print("all passed" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
