#!/usr/bin/env python3
"""Everything the picture needs to know about each voice take, in one JSON the
Remotion project imports: length, first sound (onset), a per-frame loudness
envelope (0..1), a smoothed level that rises fast and falls slowly (for bars,
rings, glows that move with the voice), where the speech starts and ends, and
the words with their times (from words.py, if <take>.words.json exists).

Usage (run from the Remotion project folder):
  python3 voicedata.py public/audio/voice/*.wav --fps 30 --out src/data/voice.json

Merges into an existing output file, so takes can be added one at a time.
In the picture:  start + take.onset + word.a  is when a word is heard.
Needs: python3, numpy, ffmpeg.
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np

SR = 24000


def load(path):
    try:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
    except FileNotFoundError:
        sys.exit("ffmpeg is not on PATH. Run scripts/doctor.mjs.")
    return np.frombuffer(raw, dtype=np.float32)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("wavs", nargs="+")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--out", default="src/data/voice.json")
    a = ap.parse_args()
    out = json.load(open(a.out, encoding="utf-8")) if os.path.exists(a.out) else {}
    for p in a.wavs:
        x = load(p)
        hop = SR // a.fps
        rms = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x), hop)])
        env = np.clip(rms / (rms.max() + 1e-9), 0, 1)
        db = 20 * np.log10(rms + 1e-9)
        raw_lvl = np.clip((db + 50) / 36, 0, 1)  # -50 dB silence .. -14 dB full
        lvl, s = [], 0.0
        for v in raw_lvl:
            s += (v - s) * (0.55 if v > s else 0.18)  # fast up, slow down
            lvl.append(round(float(s), 3))
        speech = np.where(db > -40)[0]
        start = float(speech[0] / a.fps) if len(speech) else 0.0
        end = float((speech[-1] + 1) / a.fps) if len(speech) else len(x) / SR
        onset = next((i for i, e in enumerate(env) if e > 0.08), 0) / a.fps
        name = os.path.splitext(os.path.basename(p))[0]
        wpath = os.path.splitext(p)[0] + ".words.json"
        words = []
        if os.path.exists(wpath):
            wj = json.load(open(wpath, encoding="utf-8"))
            words = wj.get("words") or [{"w": s["text"].strip(), "a": s["start"], "b": s["end"]} for s in wj.get("segments", [])]
            # word times relative to the onset, so the picture can place them from it
            words = [{"w": w["w"], "a": round(w["a"] - onset, 3), "b": round(w["b"] - onset, 3)} for w in words]
        out[name] = {"dur": round(len(x) / SR, 3), "onset": round(onset, 3), "start": round(start, 3), "end": round(end, 3),
                     "env": [round(float(e), 3) for e in env], "level": lvl, "words": words}
        print(f"{name}: {len(x) / SR:.2f}s, onset {onset:.2f}s, speech {start:.2f}-{end:.2f}s, {len(words)} words")
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"{len(out)} takes in {a.out}")


if __name__ == "__main__":
    main()
