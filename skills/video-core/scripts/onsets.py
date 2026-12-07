#!/usr/bin/env python3
"""Exact times of the hits in a stretch of a track, so a splice can sit a few ms
before a transient, or a picture event can land on it.

Modes:
  (default)  spectral flux over the whole spectrum: every new sound, so hi-hats
             and clicks rank high
  --low      only the low end (under 200 Hz): kicks, sub drops, impacts. Use
             this to find a drop or a boom under busy hats, or an impact under
             key clicks in a finished film
  --rise     the biggest short jumps in loudness (2 ms level against the 40 ms
             before it): a hit after a quieter stretch. Combine with --low for a
             sub-heavy drop

Usage:
  python3 onsets.py music.mp3 12.0 20.0           # top 12 hits between 12 s and 20 s
  python3 onsets.py music.mp3 15 17 3 --low       # the big low hits
  python3 onsets.py film-x.mp4 5.5 6.5 2 --low --rise
  python3 onsets.py music.mp3 12.0 20.0 30 --min 0.2

Prints each hit's time (seconds in the file, refined to ~1 ms) and its strength
(0 to 1, relative to the strongest hit in the window).
Needs: python3, numpy, ffmpeg.
"""
import argparse
import subprocess
import sys

import numpy as np

SR = 44100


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
        return t
    fr = np.lib.stride_tricks.sliding_window_view(seg, n)[::hop] * np.hanning(n)
    mag = np.log1p(100 * np.abs(np.fft.rfft(fr, axis=1)))
    fl = np.maximum(0, np.diff(mag, axis=0)).sum(1)
    if fl.max() <= 0:
        return t
    i = int(fl.argmax())
    return (a + (i + 1) * hop + n * 0.85) / SR


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("start", type=float)
    ap.add_argument("end", type=float)
    ap.add_argument("n", nargs="?", type=int, default=12, help="how many hits to show (default 12)")
    ap.add_argument("--min", type=float, default=0.12, help="minimum strength 0..1 (default 0.12)")
    ap.add_argument("--low", action="store_true", help="only the low end (kicks, subs, impacts)")
    ap.add_argument("--rise", action="store_true", help="rank by short jumps in loudness instead of spectral flux")
    a = ap.parse_args()
    if a.end <= a.start:
        sys.exit("end must be after start")
    try:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a.start), "-t", str(a.end - a.start), "-i", a.file,
                              "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    except FileNotFoundError:
        sys.exit("ffmpeg is not on PATH. Run scripts/doctor.mjs.")
    except subprocess.CalledProcessError as e:
        sys.exit(f"ffmpeg could not read {a.file}: {e.stderr.decode(errors='replace')[-300:]}")
    x = np.frombuffer(raw, dtype=np.float32)
    hop, n = 256, 2048
    if len(x) < n * 2:
        sys.exit("window too short")
    sig = x
    if a.low:  # keep only the low end (under ~200 Hz), zero-phase, so times do not shift
        f = np.fft.rfftfreq(len(x), 1 / SR)
        sig = np.fft.irfft(np.fft.rfft(x) / np.sqrt(1 + (f / 200.0) ** 8), n=len(x)).astype(np.float32)
    if a.rise:
        w = int(0.002 * SR)
        e = 20 * np.log10(np.sqrt((np.lib.stride_tricks.sliding_window_view(sig, w)[::w] ** 2).mean(1)) + 1e-9)
        score = np.zeros(len(e))
        for i in range(20, len(e)):
            score[i] = max(0.0, e[i] - e[i - 20:i].mean())
        score /= score.max() + 1e-12
        k = 5  # a hit is the biggest jump within +-10 ms
        peaks = [i for i in range(k, len(score) - k) if score[i] == score[i - k:i + k + 1].max() and score[i] > a.min]
        peaks = sorted(peaks, key=lambda i: -score[i])[:a.n]
        times = [(i * w / SR, score[i]) for i in peaks]
    else:
        fr = np.lib.stride_tricks.sliding_window_view(sig, n)[::hop] * np.hanning(n)
        mag = np.log1p(50 * np.abs(np.fft.rfft(fr, axis=1)))
        if a.low:
            mag = mag[:, : int(250 / (SR / n)) + 1]
        flux = np.concatenate([[0], np.maximum(0, np.diff(mag, axis=0)).sum(1)])
        flux /= flux.max() + 1e-12
        peaks = [i for i in range(2, len(flux) - 2) if flux[i] == flux[i - 2:i + 3].max() and flux[i] > a.min]
        peaks = sorted(peaks, key=lambda i: -flux[i])[:a.n]
        times = [(attack(x, (i * hop + n / 2) / SR), flux[i]) for i in peaks]
    if not times:
        print("no hits above", a.min)
    for t, st in sorted(times):
        print(f"{a.start + t:8.3f}s  strength {st:.2f}")


if __name__ == "__main__":
    main()
