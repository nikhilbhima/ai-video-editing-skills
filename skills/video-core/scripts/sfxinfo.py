#!/usr/bin/env python3
"""For every sound effect in a folder: length, where the sound starts (first
-30 dB crossing), where it peaks, and its peak level. A whoosh must be placed
so its PEAK lands on the cut, an impact so its ONSET does; mix.py uses the
same measures ("align": "peak" / "onset").

Usage:
  python3 sfxinfo.py audio/sfx
  python3 sfxinfo.py audio/sfx --out audio/sfx/info.json

Needs: python3, numpy, ffmpeg.
"""
import argparse
import glob
import json
import os
import subprocess
import sys

import numpy as np

EXT = (".wav", ".mp3", ".flac", ".m4a", ".aac", ".ogg", ".aiff", ".aif")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir")
    ap.add_argument("--out", help="also write the measures as JSON")
    a = ap.parse_args()
    files = sorted(f for f in glob.glob(os.path.join(a.dir, "**", "*"), recursive=True) if f.lower().endswith(EXT))
    if not files:
        sys.exit(f"no audio files in {a.dir}")
    out = {}
    for p in files:
        try:
            pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=channels,sample_rate",
                                 "-of", "json", p], capture_output=True, text=True).stdout
            st = json.loads(pr)["streams"][0]
            sr, ch = int(st["sample_rate"]), int(st["channels"])
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-"], capture_output=True, check=True).stdout
        except FileNotFoundError:
            sys.exit("ffmpeg/ffprobe is not on PATH. Run scripts/doctor.mjs.")
        except (ValueError, IndexError, KeyError, subprocess.CalledProcessError):
            print(f"{p}: could not read it")
            continue
        # every channel at its own rate: the peak is the largest sample on any channel
        x = np.abs(np.frombuffer(raw, dtype=np.float32).reshape(-1, ch)).max(1)
        if not len(x):
            continue
        peak = float(x.max())
        on = int(np.argmax(x > peak * 10 ** (-30 / 20)))
        k = max(1, sr // 100)  # 10 ms envelope
        env = np.convolve(x, np.ones(k) / k, mode="same")
        pk = int(np.argmax(env))
        name = os.path.relpath(p, a.dir)
        pdb = 20 * np.log10(peak + 1e-9)
        out[name] = {"len": round(len(x) / sr, 3), "onset": round(on / sr, 3), "peak": round(pk / sr, 3), "peak_db": round(pdb, 1)}
        print(f"{name:32s} len {len(x) / sr:5.2f}s  onset {on / sr:5.3f}s  peak {pk / sr:5.3f}s  {pdb:6.1f} dBFS")
    if a.out:
        json.dump(out, open(a.out, "w"), indent=1)
        print("->", a.out)


if __name__ == "__main__":
    main()
