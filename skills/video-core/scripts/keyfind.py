#!/usr/bin/env python3
"""Rough character of a track or a stretch of it: musical key (Krumhansl
profiles on a chroma vector), how much of the energy is low end, brightness
(spectral centroid) and noisiness. Useful to compare takes, to pick a sound
effect that sits in the music, and to describe a take to a human.

Usage:
  python3 keyfind.py music.mp3
  python3 keyfind.py music.mp3 14.0 30.0

Needs: python3, numpy, ffmpeg.
"""
import argparse
import subprocess
import sys

import numpy as np

SR = 22050
NOTES = "C C# D D# E F F# G G# A A# B".split()
MAJ = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MIN = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("start", nargs="?", type=float)
    ap.add_argument("end", nargs="?", type=float)
    a = ap.parse_args()
    cmd = ["ffmpeg", "-v", "error"]
    if a.start is not None:
        cmd += ["-ss", str(a.start)]
        if a.end is not None:
            cmd += ["-t", str(a.end - a.start)]
    cmd += ["-i", a.file, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    try:
        x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.float32)
    except FileNotFoundError:
        sys.exit("ffmpeg is not on PATH. Run scripts/doctor.mjs.")
    except subprocess.CalledProcessError as e:
        sys.exit(f"ffmpeg could not read {a.file}: {e.stderr.decode(errors='replace')[-300:]}")
    n = 8192
    if len(x) < n * 2:
        sys.exit("too short to analyse")
    frames = np.lib.stride_tricks.sliding_window_view(x, n)[::2048] * np.hanning(n)
    mag = np.abs(np.fft.rfft(frames, axis=1)).mean(0)
    f = np.fft.rfftfreq(n, 1 / SR)
    chroma = np.zeros(12)
    for i in range(1, len(f)):
        if 55 < f[i] < 2000:
            chroma[int(round(12 * np.log2(f[i] / 440) + 9)) % 12] += mag[i] ** 2
    chroma /= chroma.max() + 1e-12
    best = max((np.corrcoef(chroma, np.roll(p, k))[0, 1], NOTES[k] + q) for k in range(12) for p, q in ((MAJ, " major"), (MIN, " minor")))
    e = mag ** 2
    low = e[f < 120].sum() / e.sum()
    cen = (mag * f).sum() / mag.sum()
    band = (f > 1000) & (f < 6000)
    flat = np.exp(np.log(mag[band] + 1e-9).mean()) / (mag[band].mean() + 1e-9)
    top = ", ".join(NOTES[i] for i in np.argsort(chroma)[::-1][:4])
    span = f"{a.start:.1f}-{a.end:.1f}s" if a.start is not None and a.end is not None else "whole file"
    print(f"{a.file} ({span}): key ~{best[1]} (fit {best[0]:.2f}), strongest notes {top}")
    print(f"  low end <120 Hz {low * 100:.0f}% of energy, brightness {cen:.0f} Hz, noisiness {flat:.2f} (0 tonal .. 1 noise)")


if __name__ == "__main__":
    main()
