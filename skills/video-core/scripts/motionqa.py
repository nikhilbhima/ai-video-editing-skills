#!/usr/bin/env python3
"""The motion check: stills lie, so measure the motion of the delivered file.

A contact sheet can pass a film whose graphics sit frozen for most of its length: every still looks
right, and only pressing play shows that nothing moves. This prints, for a finished film:

- a motion graph, one character per half second: how much of the frame moves
- every still stretch of --still seconds or more: nothing moves anywhere in the frame (a blinking
  caret or a one-frame tick does not count as motion), marked "planned" inside a --holds window
- every planned move (--moves) that shows no motion around its time
- with --loop, whether the last frame flows into the first, and whether the render ended on frame
  N, a copy of frame 0 that shows as a stutter at the seam (render frames 0 to N-1)

Motion is measured per cell of a 64x36 grid. Grain and encoder noise stay under 3/255 in a cell;
a moving pointer, caret or word goes over it, so a small moving part counts as motion.

Usage:
  python3 motionqa.py out/film-master.mp4
  python3 motionqa.py out/film-master.mp4 --holds 12.5-14,40-44 --moves 3.0,6.2,9.8
  python3 motionqa.py out/loop.mp4 --loop
options:
  --holds A-B,...   planned still windows in seconds (text holds, the end card)
  --moves T,...     times where something must move (from the clock file)
  --still S         report still stretches of S seconds or more (default 0.5)
  --level L         a cell that changes by L/255 or more is moving (default 3)
  --loop            check the seam from the last frame into the first
  --json            print the measurements as JSON

Needs: python3, numpy, ffmpeg and ffprobe.
"""
import argparse, json, subprocess, sys
import numpy as np

W, H = 64, 36
BARS = " .:-=+*#%@"


def fps_of(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                        "-of", "csv=p=0", path], capture_output=True, text=True, check=True)
    num, den = map(int, r.stdout.strip().strip(",").split("/"))
    return num / den


def frames(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={W}:{H}:flags=area,format=gray",
                        "-f", "rawvideo", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, H, W).astype(np.float32)


def runs(mask):
    """(start, length) of each run of True"""
    out, i, n = [], 0, len(mask)
    while i < n:
        if mask[i]:
            j = i
            while j < n and mask[j]:
                j += 1
            out.append((i, j - i))
            i = j
        else:
            i += 1
    return out


def spans(text):
    out = []
    for part in filter(None, (text or "").split(",")):
        a, b = part.split("-")
        out.append((float(a), float(b)))
    return out


def measure(f, fps, level, still_s, holds, moves, loop):
    step = np.abs(np.diff(f, axis=0)).reshape(len(f) - 1, -1)  # step[i]: frame i -> i + 1
    peak = step.max(axis=1)                  # the biggest change anywhere in the frame
    share = (step >= level).mean(axis=1)     # how much of the frame moves
    rep = {"fps": round(fps, 3), "frames": len(f), "duration": round(len(f) / fps, 3)}

    # the graph: one character per half second, log scale on the moving share
    per = max(1, round(fps / 2))
    buckets = [share[i:i + per].mean() for i in range(0, len(share), per)]
    rep["graph"] = "".join(BARS[min(len(BARS) - 1, int(np.ceil(np.log10(1 + 999 * b) / 3 * (len(BARS) - 1))))]
                           for b in buckets)

    # still stretches. Up to two frames of a small change (a caret blink, a ticking digit: under 2 % of
    # the frame) inside a still do not break it; a cut or a real move does.
    still = []
    for s, k in runs(peak < level):
        gap = s - (still[-1][0] + still[-1][1]) if still else None
        if gap is not None and gap <= 2 and share[s - gap:s].max() < 0.02:
            ps, pk, pb = still[-1]
            still[-1] = (ps, s + k - ps, pb + gap)
        else:
            still.append((s, k, 0))
    rep["stills"] = []
    for s, k, blinks in still:
        start, length = s / fps, (k + 1) / fps  # k unchanged steps = k + 1 frames on screen
        if length >= still_s:
            planned = any(a - 1 / fps <= start and start + length <= b + 1 / fps for a, b in holds)
            rep["stills"].append({"start": round(start, 2), "seconds": round(length, 2), "planned": planned,
                                  "blinks": blinks})

    # planned moves must show up: something moves within a quarter second of each
    win = max(1, round(fps / 4))
    rep["moves"] = []
    for t in moves:
        k = int(round(t * fps))
        seen = peak[max(0, k - win):min(len(peak), k + win)]
        rep["moves"].append({"t": t, "moved": bool(seen.size and seen.max() >= 2 * level),
                             "peak": round(float(seen.max()) if seen.size else 0.0, 1)})

    if loop:
        seam = np.abs(f[-1] - f[0])
        steps = step.mean(axis=1)
        typical = float(np.percentile(steps[steps > 0.05], 95)) if (steps > 0.05).any() else 0.0
        rep["loop"] = {"seam": round(float(seam.mean()), 2), "seam_peak": round(float(seam.max()), 1),
                       "typical_step": round(typical, 2),
                       "repeats_first": bool(seam.max() < level and peak[0] >= level),
                       "flows": bool(seam.mean() <= max(typical, 0.5))}
    return rep


def report(rep, still_s):
    out = []
    ok = lambda good, text: out.append(("ok  " if good else "LOOK") + "  " + text)
    g = rep["graph"]
    out.append(f"      {rep['duration']:.2f} s at {rep['fps']:g} fps; motion per half second (blank = still, @ = most of the frame moves):")
    ruler = "".join(f"{s:<10d}" for s in range(0, int(len(g) / 2) + 5, 5))[:len(g)]
    out += ["      " + g[i:i + 100] + "\n      " + ruler[i:i + 100] for i in range(0, len(g), 100)]
    bad = [s for s in rep["stills"] if not s["planned"]]
    planned = [s for s in rep["stills"] if s["planned"]]
    fmt = lambda s: f"{s['start']:.2f} s for {s['seconds']:.2f} s" + (" (only blinks)" if s["blinks"] else "")
    ok(not bad, f"no unplanned still of {still_s:g} s or more" + ("" if not bad else ": " + ", ".join(fmt(s) for s in bad[:12])))
    if planned:
        out.append("      planned holds: " + ", ".join(fmt(s) for s in planned))
    for m in rep["moves"]:
        ok(m["moved"], f"move at {m['t']:.2f} s " + ("shows" if m["moved"] else f"shows nothing (peak {m['peak']}/255)"))
    if "loop" in rep:
        L = rep["loop"]
        ok(not L["repeats_first"], "the last frame is not a copy of the first" if not L["repeats_first"]
           else "the last frame repeats the first: render frames 0 to N-1, frame N is frame 0 again")
        ok(L["flows"] or L["repeats_first"], f"seam {L['seam']}/255 against a typical step of {L['typical_step']}/255"
           + ("" if L["flows"] else ": the last frame jumps into the first (pose, speed, camera, light)"))
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--holds", default="")
    ap.add_argument("--moves", default="")
    ap.add_argument("--still", type=float, default=0.5)
    ap.add_argument("--level", type=float, default=3.0)
    ap.add_argument("--loop", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    moves = [float(x) for x in a.moves.split(",") if x.strip()]
    rep = measure(frames(a.video), fps_of(a.video), a.level, a.still, spans(a.holds), moves, a.loop)
    print(json.dumps(rep, indent=1) if a.json else report(rep, a.still))
    bad = [s for s in rep["stills"] if not s["planned"]] or [m for m in rep["moves"] if not m["moved"]] \
        or ("loop" in rep and (rep["loop"]["repeats_first"] or not rep["loop"]["flows"]))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
