#!/usr/bin/env python3
"""A voice (or any sound) as levels per video frame in a few frequency bands,
for visuals that move with it: equalizer bars, lit key wells, a glowing line.
Each band is scaled from its own floor to its own loud end, so the high bands
move too; fast attack, slower release, like a real meter.

Usage:
  python3 bands.py take.wav src/data/take.bands.json        # 30 fps, 8 bands
  python3 bands.py take.wav src/data/take.bands.json 60 12

Writes {"fps", "bands", "frames": [[b0..bn], ...], "level": [...]}.
Needs: python3, numpy, ffmpeg.
"""
import argparse
import json
import subprocess
import sys

import numpy as np

SR = 24000


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio")
    ap.add_argument("out")
    ap.add_argument("fps", nargs="?", type=int, default=30)
    ap.add_argument("bands", nargs="?", type=int, default=8)
    a = ap.parse_args()
    try:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a.audio, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
    except FileNotFoundError:
        sys.exit("ffmpeg is not on PATH. Run scripts/doctor.mjs.")
    x = np.frombuffer(raw, dtype=np.float32)
    hop, n = SR // a.fps, 2048
    edges = np.geomspace(90, 6000, a.bands + 1)
    freqs = np.fft.rfftfreq(n, 1 / SR)
    frames = []
    for i in range(0, len(x), hop):
        seg = x[max(0, i + hop // 2 - n // 2): i + hop // 2 + n // 2]
        seg = np.pad(seg, (0, n - len(seg)))
        mag = np.abs(np.fft.rfft(seg * np.hanning(n)))
        frames.append([float(np.sqrt(np.mean(mag[(freqs >= lo) & (freqs < hi)] ** 2))) for lo, hi in zip(edges[:-1], edges[1:])])
    f = 20 * np.log10(np.array(frames) + 1e-6)
    lo = np.percentile(f, 20, axis=0)
    hi = np.percentile(f, 98, axis=0)
    f = np.clip((f - lo) / (hi - lo + 1e-9), 0, 1)
    level = np.clip((20 * np.log10(np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) + 1e-9 for i in range(0, len(x), hop)])) + 45) / 30, 0, 1)
    sm = np.zeros_like(f)
    for t in range(len(f)):
        prev = sm[t - 1] if t else np.zeros(a.bands)
        k = np.where(f[t] > prev, 0.75, 0.22)
        sm[t] = prev + k * (f[t] - prev)
    json.dump({"fps": a.fps, "bands": a.bands, "frames": np.round(sm, 3).tolist(), "level": np.round(level, 3).tolist()},
              open(a.out, "w"))
    print(f"{a.out}: {len(sm)} frames, mean per band {np.round(sm.mean(0), 2).tolist()}")


if __name__ == "__main__":
    main()
