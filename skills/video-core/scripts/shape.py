#!/usr/bin/env python3
"""The shape of a music take: a table of loudness per half second (dBFS, the
energy average of two quarter-second frames), the quiet quarter-seconds (30 dB
or more under the loudest), and where the drops are. Everything is measured on
quarter-second frames. This is how a take is judged without ears: pick the one
whose shape fits the story, then let a human listen.

The drop finder compares each moment's next 3 s with the 6 s before it
(loudness, plus half weight on the low end), keeps the strongest few at least
4 s apart, and snaps each to the hit that starts it. A real drop after a long
breakdown scores higher than a bass line sneaking in.

Usage:
  python3 shape.py take1.mp3 take2.mp3 ...
  python3 shape.py take.mp3 --drops 6 --no-table

Needs: python3, numpy, ffmpeg.
"""
import argparse
import subprocess
import sys

import numpy as np

SR = 22050
Q = 4  # analysis frames per second


def load(path):
    try:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
    except FileNotFoundError:
        sys.exit("ffmpeg is not on PATH. Run scripts/doctor.mjs.")
    except subprocess.CalledProcessError as e:
        print(f"{path}: ffmpeg could not read it: {e.stderr.decode(errors='replace')[-200:]}")
        return None
    return np.frombuffer(raw, dtype=np.float32)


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
    ap.add_argument("files", nargs="+")
    ap.add_argument("--drops", type=int, default=4, help="how many drops to list (default 4)")
    ap.add_argument("--no-table", action="store_true", help="skip the loudness table")
    a = ap.parse_args()
    for path in a.files:
        x = load(path)
        if x is None:
            continue
        step = SR // Q
        db, low = [], []
        for i in range(0, len(x) - step, step):
            seg = x[i:i + step]
            spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
            f = np.fft.rfftfreq(len(seg), 1 / SR)
            low.append(10 * np.log10((spec[f < 150] ** 2).sum() + 1e-12))
            db.append(20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9))
        if len(db) < 2 * Q:
            print(f"{path}: too short")
            continue
        db, low = np.array(db), np.array(low)
        print(f"{path}  {len(x) / SR:.2f}s")
        if not a.no_table:
            print("   (start of each half second, its loudness in dBFS)")
            cells = [f"{k / Q:5.1f} {emean(db[k:k + 2]):5.1f}" for k in range(0, len(db), 2)]
            for k in range(0, len(cells), 8):
                print("   " + " | ".join(cells[k:k + 8]))
        quiet = [k / Q for k in range(len(db)) if db[k] < db.max() - 30]
        print("   quiet quarter-seconds (start times):", ", ".join(f"{q:.2f}" for q in quiet[:40]) or "none")
        found = drops(x, db, low, a.drops)
        if not found:
            print("   drops: none (the take never jumps up; it builds or stays level)")
        for rank, (t, s) in enumerate(found, 1):
            print(f"   drop {rank}: {t:7.3f}s  (+{s:.1f} dB louder than the 6 s before)")


if __name__ == "__main__":
    main()
