#!/usr/bin/env python3
"""Exact tempo and beat grid of a music track.

A comb search over tempo (0.02 BPM steps, then 0.002 around the best) and phase
(4 ms, then 1 ms) on a spectral-flux envelope that weights kicks and bass. It
replaces autocorrelation, whose whole-frame lags snap different tracks to the
same wrong BPM.

Usage:
  python3 beatgrid.py music.mp3            # searches 100 to 140 BPM
  python3 beatgrid.py music.mp3 60 100     # half-time feel
  python3 beatgrid.py music.mp3 --json
  python3 beatgrid.py music.mp3 120 160 --from 14 --to 44   # one section (intros often drift)

Prints the BPM, the first beat, which beat of four is the downbeat (most low
end), the first downbeat time, the bar length and the duration.
Needs: python3, numpy, ffmpeg.
"""
import argparse
import json
import subprocess
import sys

import numpy as np

SR = 22050
HOP = 128


def load(path, start=None, end=None):
    cut = (["-ss", str(start)] if start else []) + (["-t", str(end - (start or 0))] if end else [])
    try:
        raw = subprocess.run(["ffmpeg", "-v", "error", *cut, "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
    except FileNotFoundError:
        sys.exit("ffmpeg is not on PATH. Run scripts/doctor.mjs to see how to install it.")
    except subprocess.CalledProcessError as e:
        sys.exit(f"ffmpeg could not read {path}: {e.stderr.decode(errors='replace')[-300:]}")
    return np.frombuffer(raw, dtype=np.float32)


def envelope(x):
    n = 1024
    if len(x) < n * 4:
        sys.exit("The file is too short to find a tempo.")
    frames = np.lib.stride_tricks.sliding_window_view(x, n)[::HOP] * np.hanning(n)
    mag = np.log1p(100 * np.abs(np.fft.rfft(frames, axis=1)))
    flux = np.maximum(0, np.diff(mag, axis=0))
    low = flux[:, :24].sum(1)  # below ~500 Hz: kicks and bass
    full = flux.sum(1)
    env = low / (low.max() + 1e-9) + 0.5 * full / (full.max() + 1e-9)
    return np.concatenate([[0], env])


def attack(x, t, before=0.04, after=0.04):
    """Snap an estimate to where the sound really starts: a second spectral-flux
    pass with a ~6 ms window around t. Flux ignores steady tones (sub-bass, pads)
    and fires on new energy, so hats, kicks and impacts all land within ~1 ms
    (checked on synthetic hits)."""
    a, b = max(0, int((t - before) * SR)), min(len(x), int((t + after) * SR))
    n = int(SR * 0.0058)
    hop = max(1, n // 16)
    seg = x[a:b]
    if len(seg) < n * 2:
        return None
    fr = np.lib.stride_tricks.sliding_window_view(seg, n)[::hop] * np.hanning(n)
    mag = np.log1p(100 * np.abs(np.fft.rfft(fr, axis=1)))
    fl = np.maximum(0, np.diff(mag, axis=0)).sum(1)
    if fl.max() <= 0:
        return None
    i = int(fl.argmax())
    return (a + (i + 1) * hop + n * 0.85) / SR


def search(env, t_env, dur, bpms, phase_step):
    best = (-1.0, 0.0, 0.0)
    for bpm in bpms:
        period = 60 / bpm
        beats = np.arange(0, dur - period, period)
        offs = np.arange(0, period, phase_step)
        t = beats[None, :] + offs[:, None]
        s = np.interp(t.ravel(), t_env, env).reshape(t.shape).mean(1)
        k = int(s.argmax())
        if s[k] > best[0]:
            best = (float(s[k]), float(bpm), float(offs[k]))
    return best


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("lo", nargs="?", type=float, default=100.0, help="lowest BPM to try (default 100)")
    ap.add_argument("hi", nargs="?", type=float, default=140.0, help="highest BPM to try (default 140)")
    ap.add_argument("--from", dest="t0", type=float, help="analyse from this second (times are still reported in the file)")
    ap.add_argument("--to", dest="t1", type=float, help="analyse up to this second")
    ap.add_argument("--json", action="store_true", help="print JSON")
    a = ap.parse_args()
    if a.hi <= a.lo:
        sys.exit("hi must be above lo")

    x = load(a.file, a.t0, a.t1)
    base = a.t0 or 0.0
    dur = len(x) / SR
    env = envelope(x)
    t_env = np.arange(len(env)) / (SR / HOP)

    _, bpm, _ = search(env, t_env, dur, np.arange(a.lo, a.hi, 0.02), 0.004)
    score, bpm, off = search(env, t_env, dur, np.arange(bpm - 0.03, bpm + 0.03, 0.002), 0.001)
    period = 60 / bpm
    # the flux envelope fires a little before the sound; snap the phase to the
    # real attacks of the strongest beats (median, so a missing beat does not matter)
    t = np.arange(off, dur, period)
    v = np.interp(t, t_env, env)
    strong = t[np.argsort(v)[::-1][:48]]
    shifts = [s - tb for tb in strong if (s := attack(x, tb)) is not None]
    down = max(range(4), key=lambda k: v[k::4].sum())  # on the flux grid, where the envelope peaks
    if shifts:
        shift = float(np.median(shifts))
        if off + shift < 0:  # the first attack fell before zero: count from the next beat
            down = (down - 1) % 4
        off = (off + shift) % period
    off += base
    first_down = off + down * period
    dur += base
    res = {
        "file": a.file,
        "bpm": round(bpm, 3),
        "beat": round(period, 4),
        "bar": round(period * 4, 4),
        "firstBeat": round(off, 3),
        "downbeatIndex": down,
        "firstDownbeat": round(first_down, 3),
        "duration": round(dur, 2),
    }
    if a.json:
        print(json.dumps(res))
        return
    print(f"{a.file}: {bpm:.2f} BPM  beat {period:.4f}s  bar {period * 4:.4f}s")
    print(f"  first beat {off:.3f}s, downbeat is beat {down} of 4, first downbeat {first_down:.3f}s, duration {dur:.2f}s")
    print(f"  bar n starts at {first_down:.3f} + n * {period * 4:.4f}")
    if bpm - a.lo < 0.5 or a.hi - bpm < 0.5:
        print("  note: the best tempo sits at the edge of the range; widen it (e.g. 60 100 or 140 180)")


if __name__ == "__main__":
    main()
