#!/usr/bin/env python3
"""Look at a finished video without watching it: a labelled contact sheet of
frames, the cuts (scene changes), and the loudness second by second.

Use it on YOUR delivered file (every payoff should hold at least 1.5 s; no
empty or black frames between beats; the drop where planned) and on a
REFERENCE film you are studying (where its cuts fall, when its drop lands).

Usage:
  python3 filmsheet.py out/deliver/film-x.mp4 out/check.jpg              # 2 frames a second
  python3 filmsheet.py film.mp4 out/drop.jpg --from 7 --to 10 --fps 10   # one transition up close
  options: --cols 8  --width 240  --scene 0.3 (cut threshold)  --no-audio

Needs: python3, numpy, ffmpeg (Pillow for labels; without it the sheet is unlabelled).
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys
import tempfile

import numpy as np


def run(cmd, **kw):
    try:
        return subprocess.run(cmd, capture_output=True, **kw)
    except FileNotFoundError:
        sys.exit(f"{cmd[0]} is not on PATH. Run scripts/doctor.mjs.")


def probe(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate",
             "-of", "json", path], text=True)
    if r.returncode:
        sys.exit(f"ffprobe could not read {path}")
    d = json.loads(r.stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    has_audio = any(s["codec_type"] == "audio" for s in d["streams"])
    return float(d["format"]["duration"]), v, has_audio


SR = 22050
Q = 4  # loudness frames per second for the drop finder


def emean(v):
    """mean in the energy domain, back in dB"""
    return 10 * np.log10(np.mean(10 ** (np.asarray(v) / 10)) + 1e-12)


def edb(v):
    return 10 * np.log10(np.mean(np.asarray(v, dtype=np.float64) ** 2) + 1e-12)


def attack(x, t, before=0.04, after=0.04):
    """refine a hit to ~1 ms with a short (~6 ms) spectral flux"""
    a, b = max(0, int((t - before) * SR)), min(len(x), int((t + after) * SR))
    n = int(SR * 0.0058)
    h = max(1, n // 16)
    seg = x[a:b]
    if len(seg) < n * 2:
        return t
    fr = np.lib.stride_tricks.sliding_window_view(seg, n)[::h] * np.hanning(n)
    mag = np.log1p(100 * np.abs(np.fft.rfft(fr, axis=1)))
    fl = np.maximum(0, np.diff(mag, axis=0)).sum(1)
    return (a + (int(fl.argmax()) + 1) * h + n * 0.85) / SR


def snap(x, t, before=0.5, after=1.5):
    """The hit that starts the drop near t: of the hits in the window, the one
    with the biggest jump from the half second before it to the half second
    after it (a drum fill or a whoosh before the drop does not win, the drop does)."""
    a, b = max(0, int((t - before) * SR)), min(len(x), int((t + after) * SR))
    seg = x[a:b]
    n, hop = 1024, 128
    if len(seg) < n * 4:
        return t
    fr = np.lib.stride_tricks.sliding_window_view(seg, n)[::hop] * np.hanning(n)
    mag = np.log1p(100 * np.abs(np.fft.rfft(fr, axis=1)))
    fl = np.concatenate([[0], np.maximum(0, np.diff(mag, axis=0)).sum(1)])
    fl /= fl.max() + 1e-12
    best = None
    half, short = SR // 2, int(0.15 * SR)
    for i in range(2, len(fl) - 2):
        if fl[i] == fl[i - 2:i + 3].max() and fl[i] > 0.25:
            tt = (a + i * hop + n // 2) / SR
            j = int(tt * SR)
            # the 0.15 s right after the hit against the 0.5 s before it: a whoosh or
            # a fill leading in loses to the hit it leads into
            rise = edb(x[j:j + short]) - edb(x[max(0, j - half):j])
            if best is None or rise > best[0]:
                best = (rise, tt)
    return attack(x, best[1]) if best else t


def drops(x, db, low, top, after=3.0, before=6.0, gap=4.0):
    n, m = int(after * Q), int(before * Q)
    sc = np.full(len(db), -np.inf)
    for k in range(Q, len(db) - n + 1):
        a = slice(max(0, k - m), k)
        b = slice(k, k + n)
        sc[k] = (emean(db[b]) - emean(db[a])) + 0.5 * (emean(low[b]) - emean(low[a]))
    picks = []
    for k in np.argsort(sc)[::-1]:
        if not np.isfinite(sc[k]) or sc[k] <= 1.0:
            break
        if all(abs(k - j) >= gap * Q for j in picks):
            picks.append(int(k))
        if len(picks) >= top:
            break
    return [(snap(x, k / Q), float(sc[k])) for k in picks]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("out")
    ap.add_argument("--fps", type=float, default=2.0, help="frames per second on the sheet (default 2)")
    ap.add_argument("--from", dest="t0", type=float, default=0.0)
    ap.add_argument("--to", dest="t1", type=float)
    ap.add_argument("--cols", type=int, default=8)
    ap.add_argument("--width", type=int, default=240)
    ap.add_argument("--scene", type=float, default=0.3, help="cut detection threshold 0..1 (default 0.3)")
    ap.add_argument("--no-audio", action="store_true")
    a = ap.parse_args()
    dur, v, has_audio = probe(a.video)
    if not v:
        sys.exit("no video stream")
    t1 = min(a.t1 if a.t1 is not None else dur, dur)
    span = max(0.01, t1 - a.t0)
    print(f"{a.video}: {dur:.2f}s  {v.get('width')}x{v.get('height')}  {v.get('r_frame_rate')} fps")

    num, den = (int(x) for x in v["r_frame_rate"].split("/"))
    src_fps = num / den
    step = max(1, round(src_fps / a.fps))
    f0 = round(a.t0 * src_fps)
    f1 = round(t1 * src_fps)
    with tempfile.TemporaryDirectory() as td:
        # exact frames by index: tile i is frame f0 + i * step, shown at its true time
        sel = f"select='between(n\\,{f0}\\,{f1})*not(mod(n-{f0}\\,{step}))',scale={a.width}:-2"
        r = run(["ffmpeg", "-v", "error", "-i", a.video, "-an", "-vf", sel, "-fps_mode", "vfr", os.path.join(td, "f%05d.jpg")])
        frames = sorted(f for f in os.listdir(td) if f.endswith(".jpg"))
        if not frames:
            sys.exit("no frames extracted:\n" + r.stderr.decode(errors="replace")[-300:])
        stamp = [(f0 + i * step) / src_fps for i in range(len(frames))]
        try:
            from PIL import Image, ImageDraw
            ims = [Image.open(os.path.join(td, f)).convert("RGB") for f in frames]
            w, h = ims[0].size
            rows = math.ceil(len(ims) / a.cols)
            sheet = Image.new("RGB", (w * a.cols, h * rows), "#202020")
            d = ImageDraw.Draw(sheet)
            for i, im in enumerate(ims):
                x, y = (i % a.cols) * w, (i // a.cols) * h
                sheet.paste(im, (x, y))
                t = f"{stamp[i]:.2f}s"
                d.rectangle([x + 3, y + 3, x + 8 + 7 * len(t), y + 18], fill="#000000")
                d.text((x + 5, y + 4), t, fill="#ffe14d")
            os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
            sheet.save(a.out, quality=86)
        except ImportError:
            rows = math.ceil(len(frames) / a.cols)
            run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(td, "f%05d.jpg"), "-vf", f"tile={a.cols}x{rows}",
                 "-frames:v", "1", a.out])
            print("  (Pillow not installed: sheet has no time labels)")
    print(f"  sheet: {a.out} ({len(frames)} frames, every {step} source frames = {src_fps / step:.2f} per second, {stamp[0]:.2f}s to {stamp[-1]:.2f}s)")

    # cuts
    r = run(["ffmpeg", "-hide_banner", "-ss", str(a.t0), "-t", str(span), "-i", a.video, "-an",
             "-vf", f"select='gt(scene,{a.scene})',showinfo", "-f", "null", "-"], text=True)
    cuts = [a.t0 + float(x) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)]
    if cuts:
        gaps = np.diff([a.t0] + cuts + [t1])
        print(f"  cuts ({len(cuts)}): " + ", ".join(f"{c:.2f}" for c in cuts))
        print(f"  shot lengths: shortest {gaps.min():.2f}s, median {np.median(gaps):.2f}s, longest {gaps.max():.2f}s")
    else:
        print("  cuts: none above the threshold (continuous camera, or try --scene 0.2)")

    # empty frames: (almost) nothing on screen for 0.1 s or more. A dark stage with
    # a line of text does not count; a black gap between beats does.
    r = run(["ffmpeg", "-hide_banner", "-ss", str(a.t0), "-t", str(span), "-i", a.video, "-an",
             "-vf", "blackdetect=d=0.1:pic_th=0.998:pix_th=0.06", "-f", "null", "-"], text=True)
    blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r.stderr)
    if blacks:
        print("  EMPTY FRAMES (nothing on screen): " + ", ".join(f"{a.t0 + float(s):.2f}-{a.t0 + float(e):.2f}s" for s, e in blacks))
    else:
        print("  empty frames: none")

    if has_audio and not a.no_audio:
        sr = 16000
        raw = run(["ffmpeg", "-v", "error", "-ss", str(a.t0), "-t", str(span), "-i", a.video, "-ac", "1", "-ar", str(sr),
                   "-f", "f32le", "-"]).stdout
        x = np.frombuffer(raw, dtype=np.float32)
        secs = [20 * np.log10(np.sqrt(np.mean(x[i:i + sr] ** 2)) + 1e-9) for i in range(0, len(x), sr)]
        cells = [f"{a.t0 + i:4.0f}s {d:5.1f}" for i, d in enumerate(secs)]
        print("  loudness per second (dBFS):")
        for k in range(0, len(cells), 8):
            print("    " + " | ".join(cells[k:k + 8]))
        y = np.frombuffer(run(["ffmpeg", "-v", "error", "-ss", str(a.t0), "-t", str(span), "-i", a.video, "-ac", "1",
                               "-ar", str(SR), "-f", "f32le", "-"]).stdout, dtype=np.float32)
        hop = SR // Q
        dbs, lows = [], []
        for i in range(0, len(y) - hop, hop):
            seg = y[i:i + hop]
            spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
            fq = np.fft.rfftfreq(len(seg), 1 / SR)
            lows.append(10 * np.log10((spec[fq < 150] ** 2).sum() + 1e-12))
            dbs.append(20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9))
        if len(dbs) > 2 * Q:
            found = drops(y, np.array(dbs), np.array(lows), 3)
            if found:
                print("  drops (next 3 s vs the 6 s before): " + ", ".join(f"{a.t0 + t:.3f}s (+{sc:.1f} dB)" for t, sc in found))
            else:
                print("  drops: none (no sudden rise in loudness)")
        r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", a.video, "-af", "ebur128=peak=true", "-f", "null", "-"], text=True)
        s = r.stderr[r.stderr.rfind("Summary"):]
        vals = re.findall(r"(I|LRA|Peak):\s+(-?[\d.]+|-inf)\s+(\w+)", s)
        print("  whole file: " + "  ".join(f"{k} {v} {u}" for k, v, u in vals))


if __name__ == "__main__":
    main()
