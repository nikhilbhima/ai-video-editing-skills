#!/usr/bin/env python3
"""The 9:16 picture of a talk clip cut from a multi-camera 16:9 source (a studio podcast with a close-up
camera, a two-shot and a wide). Every piece of the edit list is taken from the source at its own time,
cropped around the speaker shot by shot like a locked-off camera, upscaled with Lanczos, written at the
edit's frame rate as one plate for Remotion or HyperFrames to put graphics over.

What it does, in order:
  1. decodes every source frame the edit touches, once (a frames folder you can reuse)
  2. finds faces on them (Apple Vision, faces.swift) unless --faces gives a file
  3. finds camera cuts along the edit's clock (frame differences; source jumps count as cuts too)
  4. gives each shot one fixed crop: a close-up at full height, a shot where the face is small (a
     two-shot) zoomed in (--two 2.8), centred on the speaker's median face with a little look room
  5. a flash of another camera under 0.2 s repeats the frame before it; a source jump that a camera cut
     follows within 0.2 s holds the frame before the jump until that cut (no 4-frame jump shows)
  6. writes the plate (keyframe every 6 frames so a renderer can seek it) and shots.json: each shot's
     time, camera, zoom, crop and the face box in output pixels (to place cards and captions)

The edit list is JSON: {"seconds": 51.9, "pieces": [{"src": 739.83, "dur": 1.936, "at": 0.0}, ...]}.
A piece with "hold": true shows the frame its source time starts on for its whole length. Use holds
only under an end card: a held frame mid-clip reads as the clip ending. A piece with "vdelay": 0.33
shows its picture that many seconds late (source frames from src - 0.33 on) while the sound, the cuts
and the captions keep their clock: the fix for a stretch of a recording whose picture runs ahead of
its voice (measure it first, see references/footage-fixes.md).

Usage:
  python3 scripts/reframe.py --source talk.mp4 --edl edit/edl.json --work edit/reframe --out plate.mp4 \\
      --shots shots.json --pick right --tail 4.4
  python3 scripts/reframe.py ... --dry          (stop after shots.json, to check the crops first)
options:
  --pick largest|left|right   which face is the speaker when the camera sees two (default largest; in a
                              two-shot the guest's face can be the bigger one, so say which side)
  --two 2.8                   zoom for shots where the speaker's face is small (two-shot or wide)
  --small 200                 a face narrower than this (source px) marks such a shot
  --tail 4.4                  hold the last frame this long after the edit (under the end card)
  --overrides o.json          per-shot crops: [{"frames": [a, b], "cam": "wide", "s": 1.778, "x0": 822,
                              "y0": 0, "keys": [[a, 822], [b, 795]]}] for shots whose first source frame
                              falls in [a, b]; "keys" pans the crop between source frames (smoothstep),
                              like an operator following the action (a handshake, a lean-in)
  --fps 30 --crf 13

Needs: python3, numpy, Pillow, ffmpeg; Apple Vision (macOS) through faces.swift from the video-core
skill installed next to this one, or --faces from another tool (lines "path x y w h", the source
frame number as the file name, for example from MediaPipe or OpenCV off a Mac).
"""
import argparse, glob, json, os, shutil, subprocess, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920


def faces_tool():
    """faces.swift from the shared video-core skill (or next to this script)"""
    for p in (os.path.join(HERE, "..", "..", "video-core", "scripts", "faces.swift"), os.path.join(HERE, "faces.swift")):
        if os.path.exists(p):
            if not shutil.which("swift"):
                sys.exit("faces.swift needs macOS and the Xcode command line tools; or pass --faces from another face tool")
            return os.path.normpath(p)
    sys.exit("faces.swift not found: install the video-core skill next to this one, or pass --faces")


def x_at(v, i):
    """crop x for source frame i: the shot's x, or eased between its keys"""
    ks = v.get("keys")
    if not ks: return v["x0"]
    if i <= ks[0][0]: return ks[0][1]
    for (a, xa), (b, xb) in zip(ks, ks[1:]):
        if i <= b:
            u = (i - a) / (b - a); u = u * u * (3 - 2 * u)
            return xa + (xb - xa) * u
    return ks[-1][1]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k in ("source", "edl", "work", "out", "shots"): ap.add_argument("--" + k, required=True)
    ap.add_argument("--faces"); ap.add_argument("--overrides")
    ap.add_argument("--pick", choices=["largest", "left", "right"], default="largest")
    ap.add_argument("--two", type=float, default=2.8); ap.add_argument("--small", type=float, default=200)
    ap.add_argument("--tail", type=float, default=0.0)
    ap.add_argument("--fps", type=float, default=30); ap.add_argument("--crf", type=int, default=13)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate,width,height",
                        "-of", "json", a.source], capture_output=True, text=True, check=True)
    st = json.loads(r.stdout)["streams"][0]; n, m = map(int, st["r_frame_rate"].split("/"))
    FPS_SRC, SW, SH = n / m, st["width"], st["height"]
    FPS = a.fps
    edl = json.load(open(a.edl)); pieces = edl["pieces"]
    overrides = json.load(open(a.overrides)) if a.overrides else []
    FR = os.path.join(a.work, "frames"); os.makedirs(FR, exist_ok=True)

    # 1. every source frame the edit touches, once
    total = round(edl["seconds"] * FPS)
    plan = []
    for k in range(total):
        T = k / FPS
        p = next((p for p in pieces if p["at"] <= T + 1e-9 < p["at"] + p["dur"]), pieces[-1])
        t = p["src"] - 0.001 if p.get("hold") else p["src"] + (T - p["at"])
        t -= p.get("vdelay", 0.0)  # picture shown late, sound and captions keep their clock
        plan.append(max(0, int(t * FPS_SRC + 1e-6)))
    need = sorted(set(plan))
    missing = [i for i in need if not os.path.exists(os.path.join(FR, f"{i:06d}.jpg"))]
    if missing:
        runs, cur = [], [missing[0], missing[0]]
        for i in missing[1:]:
            if i - cur[1] > 48: runs.append(cur); cur = [i, i]
            cur[1] = i
        runs.append(cur)
        for s, e in runs:
            tmp = os.path.join(FR, "tmp"); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0.0, (s - 0.5) / FPS_SRC):.6f}", "-i", a.source, "-frames:v", str(e - s + 1),
                            "-q:v", "1", os.path.join(tmp, "%06d.jpg")], check=True)
            for j, f in enumerate(sorted(glob.glob(os.path.join(tmp, "*.jpg")))):
                os.replace(f, os.path.join(FR, f"{s + j:06d}.jpg"))
            shutil.rmtree(tmp)
    print("source frames", len(need))

    # 2. faces on every used frame
    ff = a.faces or os.path.join(a.work, "faces.txt")
    if not os.path.exists(ff):
        files = [os.path.join(FR, f"{i:06d}.jpg") for i in need]
        tool = faces_tool()
        with open(ff, "w") as out:
            for c in range(0, len(files), 200):
                out.write(subprocess.run(["swift", tool] + files[c:c + 200],
                                         capture_output=True, text=True).stdout)
    seen = {}
    for line in open(ff):
        parts = line.split()
        if len(parts) < 5: continue
        i = int(os.path.splitext(os.path.basename(parts[0]))[0]); x, y, w, h = map(int, parts[1:5])
        seen.setdefault(i, []).append((x, y, w, h))
    key = {"largest": lambda f: f[2], "left": lambda f: -(f[0] + f[2] / 2), "right": lambda f: f[0] + f[2] / 2}[a.pick]
    faces = {i: max(fs, key=key) for i, fs in seen.items()}

    # 3. camera cuts along the output clock
    def small(i):
        return np.asarray(Image.open(os.path.join(FR, f"{i:06d}.jpg")).convert("L").resize((96, 54)), dtype=np.float32)
    shots, start, prev = [], 0, small(plan[0])
    for k in range(1, total):
        if plan[k] == plan[k - 1]: continue
        cur = small(plan[k]); d = np.mean(np.abs(cur - prev))
        if d > 18 or (plan[k] - plan[k - 1] != 1 and d > 9):
            shots.append((start, k)); start = k
        prev = cur
    shots.append((start, total))

    # 4. one crop per shot
    info = []
    for s, e in shots:
        fs = [faces[plan[k]] for k in range(s, e) if plan[k] in faces]
        if not fs:
            info.append(None); continue
        w = float(np.median([f[2] for f in fs])); cx = float(np.median([f[0] + f[2] / 2 for f in fs]))
        fy = float(np.median([f[1] for f in fs]))
        two = w < a.small
        sc = a.two if two else H / SH
        cw, ch = W / sc, H / sc
        x0 = min(max(cx - 0.10 * w - cw / 2, 0), SW - cw)
        y0 = min(max(fy - 0.62 * w - 0.17 * ch, 0), SH - ch) if two else 0.0
        fix = next((o for o in overrides if o["frames"][0] <= plan[s] <= o["frames"][1]), None)
        if fix: sc, x0, y0 = fix.get("s", sc), fix.get("x0", x0), fix.get("y0", y0)
        v = {"k0": s, "k1": e, "t0": round(s / FPS, 3), "t1": round(e / FPS, 3),
             "cam": fix.get("cam", "two" if two else "close") if fix else ("two" if two else "close"),
             "s": sc, "x0": round(x0, 1), "y0": round(y0, 1), "face": [round((cx - w / 2 - x0) * sc), round((fy - y0) * sc), round(w * sc)]}
        if fix and "keys" in fix: v["keys"] = fix["keys"]
        info.append(v)
    if not any(info):
        sys.exit("no face found on any frame the edit uses: check the faces file (--faces) and the source")
    for j, v in enumerate(info):  # a shot with no face found takes its neighbour's crop
        if v is None:
            nb = next(info[i] for i in list(range(j - 1, -1, -1)) + list(range(j + 1, len(info))) if info[i])
            s, e = shots[j]
            info[j] = dict(nb, k0=s, k1=e, t0=round(s / FPS, 3), t1=round(e / FPS, 3))
    for j in range(1, len(info)):  # a flash of another camera repeats the frame before it, in the shot before it
        if info[j]["k1"] - info[j]["k0"] < round(0.2 * FPS):
            s, e = shots[j]
            for k in range(s, e): plan[k] = plan[s - 1]
            info[j] = dict(info[j - 1], k0=s, k1=e, t0=info[j]["t0"], t1=info[j]["t1"])
            print("flash held", s, "to", e)
    cut_at = {s for s, e in shots}
    for k in range(1, total):  # a jump just before a camera cut holds the frame before the jump until the cut
        if plan[k] - plan[k - 1] != 1 and plan[k] != plan[k - 1] and k not in cut_at:
            nxt = next((c for c in sorted(cut_at) if c > k), None)
            if nxt is not None and nxt - k <= round(0.2 * FPS):
                for j in range(k, nxt): plan[j] = plan[k - 1]
                print("held", k, "to", nxt)
    json.dump(info, open(a.shots, "w"), indent=1)
    for v in info: print({k: v[k] for k in ("t0", "t1", "cam", "s", "x0", "y0")})
    if a.dry: return

    # 5. the plate. Shots are looked up by frame number: their rounded times would hand a shot's first
    # frame (3.2667 s stored as 3.267) the previous shot's crop, a one-frame flash a viewer catches
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv", "-c:v", "libx264",
                            "-crf", str(a.crf), "-preset", "medium", "-g", "6", "-bf", "0", "-colorspace", "bt709",
                            "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    cache, last = {}, None
    for k in range(total):
        v = next(v for v in info if v["k0"] <= k < v["k1"])
        x0 = x_at(v, plan[k]); ck = (plan[k], x0, v["y0"], v["s"])
        if ck not in cache:
            cache.clear()
            im = Image.open(os.path.join(FR, f"{plan[k]:06d}.jpg")).convert("RGB")
            cw, ch = W / v["s"], H / v["s"]
            cache[ck] = im.resize((W, H), Image.LANCZOS, box=(x0, v["y0"], x0 + cw, v["y0"] + ch)).tobytes()
        last = cache[ck]; enc.stdin.write(last)
    for _ in range(round(a.tail * FPS)): enc.stdin.write(last)
    enc.stdin.close(); enc.wait()
    print(f"plate {total} frames + {round(a.tail * FPS)} held, {total / FPS + a.tail:.2f} s -> {a.out}")


if __name__ == "__main__":
    sys.exit(main())
