#!/usr/bin/env python3
"""Checks for motionqa.py on small clips made with ffmpeg: a box that freezes for a second under film
grain, a blinking caret next to a hard cut, and a loop rendered right (frames 0 to N-1) and wrong
(frame N included). Run it after changing motionqa.py:

  python3 tests/test_motionqa.py        (from the repo root)
"""
import os
import subprocess
import sys
import tempfile

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "video-core", "scripts")
sys.path.insert(0, SCRIPTS)
import motionqa  # noqa: E402

ok = True


def check(name, cond, detail):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name + ": " + detail)


def make(path, src, vf, frames=None):
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", src, "-filter_complex", vf]
    if frames:
        cmd += ["-frames:v", str(frames)]
    subprocess.run(cmd + ["-c:v", "libx264", "-preset", "ultrafast", "-crf", "18", "-pix_fmt", "yuv420p", path], check=True)


def run(path, holds="", moves=(), loop=False):
    return motionqa.measure(motionqa.frames(path), motionqa.fps_of(path), 3.0, 0.5, motionqa.spans(holds), list(moves), loop)


with tempfile.TemporaryDirectory() as d:
    # a white box moves for 2 s, stops for 1 s, moves again; grain on every frame
    frozen = os.path.join(d, "frozen.mp4")
    make(frozen, "color=c=0x202020:s=1280x720:r=30:d=4",
         "color=c=white:s=80x80:r=30:d=4[b];[0][b]overlay=x='if(lt(t,2),100+200*t,if(lt(t,3),500,500+200*(t-3)))':y=320,"
         "noise=alls=10:allf=t")
    r = run(frozen, moves=(1.0, 2.5))
    st = r["stills"]
    check("one still under grain", len(st) == 1, str(st))
    check("still where the box stops", st and abs(st[0]["start"] - 2.0) <= 0.07 and abs(st[0]["seconds"] - 1.0) <= 0.1, str(st))
    check("unplanned", st and not st[0]["planned"], "no hold given")
    check("move at 1.0 s shows", r["moves"][0]["moved"], str(r["moves"][0]))
    check("move at 2.5 s shows nothing", not r["moves"][1]["moved"], str(r["moves"][1]))
    r = run(frozen, holds="1.9-3.1")
    check("planned hold", r["stills"] and r["stills"][0]["planned"], str(r["stills"]))

    # a held card with a blinking caret, then a hard cut to another held card at 1.5 s
    caret = os.path.join(d, "caret.mp4")
    make(caret, "color=c=0x303030:s=1280x720:r=30:d=3",
         "drawbox=x=600:y=340:w=6:h=40:color=white:t=fill:enable='lt(mod(t\\,1)\\,0.5)',"
         "drawbox=x=0:y=0:w=1280:h=720:color=0x806040:t=fill:enable='gte(t\\,1.5)'")
    st = run(caret)["stills"]
    check("caret does not break the hold", len(st) == 2 and st[0]["blinks"] >= 1 and abs(st[0]["seconds"] - 1.5) <= 0.1, str(st))
    check("the cut does break it", len(st) == 2 and abs(st[1]["start"] - 1.5) <= 0.07, str(st))

    # a box circling once every 60 frames: frames 0-59 loop clean, frames 0-60 repeat frame 0 at the seam
    circle = "color=c=white:s=60x60:r=30[b];[0][b]overlay=x='610+300*cos(2*PI*n/60)':y='330+200*sin(2*PI*n/60)'"
    good, bad = os.path.join(d, "good.mp4"), os.path.join(d, "bad.mp4")
    make(good, "color=c=0x202020:s=1280x720:r=30", circle, frames=60)
    make(bad, "color=c=0x202020:s=1280x720:r=30", circle, frames=61)
    L = run(good, loop=True)["loop"]
    check("clean loop flows", L["flows"] and not L["repeats_first"], str(L))
    L = run(bad, loop=True)["loop"]
    check("frame N repeats frame 0", L["repeats_first"], str(L))

print("all passed" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
