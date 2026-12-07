#!/usr/bin/env python3
"""Measure voiceover takes, because the agent cannot hear them: length, where
the speech starts and ends, median pitch (lower reads deeper), pitch spread in
semitones (a flat line reads robotic), peak level, and a 50 ms strip of the
loudness ('#' loud, '+' speech, '.' quiet) that shows fillers and pauses.

Pick the two or three best takes on these numbers, then let a human choose by ear.

Usage:
  python3 takes.py audio/voice                 # every audio file in the folder
  python3 takes.py audio/voice/hook_*.wav
  python3 takes.py audio/voice --no-strip

Needs: python3, numpy, ffmpeg.
"""
import argparse
import glob
import os
import subprocess
import sys

import numpy as np

SR = 24000
EXT = (".wav", ".mp3", ".flac", ".m4a", ".aac", ".ogg", ".aiff", ".aif")


def load(path):
    try:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
    except FileNotFoundError:
        sys.exit("ffmpeg is not on PATH. Run scripts/doctor.mjs.")
    return np.frombuffer(raw, dtype=np.float32)


def f0(frame, lo=60, hi=400):
    frame = frame - frame.mean()
    if np.sqrt((frame ** 2).mean()) < 0.02:
        return None
    ac = np.correlate(frame, frame, "full")[len(frame) - 1:]
    a, b = int(SR / hi), int(SR / lo)
    if b >= len(ac):
        return None
    lag = a + int(np.argmax(ac[a:b]))
    if ac[lag] < 0.45 * ac[0]:
        return None
    return SR / lag


def files_from(args):
    out = []
    for p in args:
        if os.path.isdir(p):
            out += sorted(f for f in glob.glob(os.path.join(p, "*")) if f.lower().endswith(EXT))
        else:
            out.append(p)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+", help="files or folders")
    ap.add_argument("--no-strip", action="store_true", help="skip the loudness strip")
    a = ap.parse_args()
    files = files_from(a.paths)
    if not files:
        sys.exit("no audio files found")
    for path in files:
        x = load(path)
        if len(x) < SR // 10:
            print(f"{os.path.basename(path)}: too short")
            continue
        hop, win = SR // 100, SR // 25
        rms = np.array([np.sqrt((x[i:i + win] ** 2).mean()) for i in range(0, len(x) - win, hop)])
        db = 20 * np.log10(rms + 1e-9)
        voiced = np.where(db > db.max() - 35)[0]
        s0 = voiced[0] * 0.01 if len(voiced) else 0
        s1 = (voiced[-1] * 0.01 + win / SR) if len(voiced) else 0
        ps = np.array([p for i in range(0, len(x) - win, hop * 2) if (p := f0(x[i:i + win]))])
        med = float(np.median(ps)) if len(ps) else 0
        spread = float(np.std(12 * np.log2(ps / med))) if len(ps) else 0
        peak = 20 * np.log10(np.abs(x).max() + 1e-9)
        print(f"{os.path.basename(path):28s} {len(x) / SR:5.2f}s  speech {s0:4.2f}-{s1:4.2f}s  "
              f"f0 {med:4.0f} Hz  spread {spread:4.1f} st  peak {peak:5.1f} dBFS")
        if not a.no_strip:
            h = SR // 20
            d50 = np.array([20 * np.log10(np.sqrt(np.mean(x[i:i + h] ** 2)) + 1e-9) for i in range(0, len(x), h)])
            top = d50.max()
            strip = "".join("#" if v > top - 12 else "+" if v > top - 30 else "." for v in d50)
            print("   " + "|".join(strip[i:i + 20] for i in range(0, len(strip), 20)) + "   (one char = 50 ms, | = 1 s)")


if __name__ == "__main__":
    main()
