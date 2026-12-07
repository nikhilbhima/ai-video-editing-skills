#!/usr/bin/env python3
"""Re-cut a music take so its drop and hits land where the story needs them.

Music models do not honour section timestamps in a prompt (a drop asked for at
6 s arrives at 8.2 s). So: generate, measure (beatgrid.py, onsets.py, shape.py),
then rebuild the track from pieces of itself. Each splice should sit a few ms
before a hit or in the quiet dip just before it; pieces are joined with short
equal-power crossfades and every join is checked for clicks.

PIECES.json is either a list of [film_start_or_null, src_start, src_end]:
  [[0.5, 0.0, 6.84], [null, 13.268, 15.415], [null, 26.95, 44.0]]
or an object with options:
  {"crossfade": 0.012, "length": 45,
   "pieces": [{"at": 0.5, "from": 0.0, "to": 6.84},
              {"from": 19.7, "to": 22.4, "fadeOut": 0.3, "silenceAfter": 0.62, "gain": -2},
              {"from": 26.95, "to": 44.0}]}
"at" pins a piece to a film time; without it a piece follows the previous one.
"gain" is in dB. "fadeOut" fades the end of a piece (then no crossfade into it).

Usage:
  python3 recut.py take.mp3 pieces.json score.wav
Prints where every piece landed in the film and flags any join that may click.
Needs: python3, numpy, ffmpeg.
"""
import argparse
import json
import subprocess
import sys
import wave

import numpy as np

SR = 48000


def load(path):
    try:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
    except FileNotFoundError:
        sys.exit("ffmpeg is not on PATH. Run scripts/doctor.mjs.")
    except subprocess.CalledProcessError as e:
        sys.exit(f"ffmpeg could not read {path}: {e.stderr.decode(errors='replace')[-300:]}")
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)


def parse(spec):
    xf = 0.012
    length = None
    items = spec
    if isinstance(spec, dict):
        xf = float(spec.get("crossfade", xf))
        length = spec.get("length")
        items = spec["pieces"]
    pieces = []
    for p in items:
        if isinstance(p, (list, tuple)):
            pieces.append({"at": p[0], "from": float(p[1]), "to": float(p[2])})
        else:
            pieces.append(dict(p))
    for i, p in enumerate(pieces):
        if p["to"] <= p["from"]:
            sys.exit(f"piece {i}: 'to' must be after 'from'")
    if pieces and pieces[0].get("at") is None:
        pieces[0]["at"] = 0.0
    return pieces, xf, length


def click_check(y, joins):
    out = []
    step = np.abs(np.diff(y.mean(1)))
    for j in joins:
        i = int(j * SR)
        a, b = max(0, i - int(0.002 * SR)), min(len(step), i + int(0.002 * SR))
        c, d = max(0, i - int(0.05 * SR)), min(len(step), i + int(0.05 * SR))
        if b <= a or d <= c:
            continue
        local = step[a:b].max()
        typical = np.percentile(step[c:d], 95) + 1e-6
        out.append((j, local / typical))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("pieces", help="JSON file with the pieces (see --help text above)")
    ap.add_argument("out", help="output WAV (48 kHz stereo)")
    a = ap.parse_args()
    pieces, xf_s, length = parse(json.load(open(a.pieces)))
    x = load(a.src)
    src_len = len(x) / SR
    XF = max(1, int(xf_s * SR))
    th = np.linspace(0, np.pi / 2, XF)
    fade_in, fade_out = np.sin(th), np.cos(th)  # equal power

    placed = []
    t = 0.0
    prev_faded = True
    for i, p in enumerate(pieces):
        if p["to"] > src_len + 1e-3:
            print(f"warning: piece {i} ends at {p['to']}s but the take is {src_len:.2f}s long; cut short")
        if p.get("at") is not None:
            t = float(p["at"])
        overlap = i > 0 and not prev_faded and p.get("at") is None
        # on a crossfade the incoming piece starts XF early, so its "from" lands
        # exactly where the previous piece ends and the beat grid stays intact
        a0 = int(p["from"] * SR)
        pre = min(XF, a0) if overlap else 0
        seg = x[a0 - pre:int(min(p["to"], src_len) * SR)].copy()
        if "gain" in p:
            seg *= 10 ** (float(p["gain"]) / 20)
        if i > 0 and len(seg) > XF:
            seg[:XF] *= fade_in[:, None]
        fo = p.get("fadeOut")
        if fo:
            f = min(len(seg), int(float(fo) * SR))
            seg[-f:] *= (np.cos(np.linspace(0, np.pi / 2, f)) ** 2)[:, None]
        elif i < len(pieces) - 1 and len(seg) > XF:
            seg[-XF:] *= fade_out[:, None]
        start = int(round(t * SR)) - pre
        placed.append((max(0, start), seg, p, pre))
        t = (max(0, start) + len(seg)) / SR + float(p.get("silenceAfter", 0))
        prev_faded = bool(fo) or float(p.get("silenceAfter", 0)) > 0

    end = max(s + len(seg) for s, seg, _, _ in placed)
    total = int(float(length) * SR) if length else end
    y = np.zeros((max(total, end), 2), dtype=np.float32)
    joins = []
    for k, (s, seg, p, pre) in enumerate(placed):
        y[s:s + len(seg)] += seg
        if k > 0:
            joins.append((s + pre) / SR - (xf_s / 2 if pre else 0))
        print(f"film {(s + pre) / SR:7.3f}s  <- take {p['from']:.3f}..{p['to']:.3f}s" + (f"  gain {p['gain']} dB" if "gain" in p else ""))
    y = y[:total]
    peak = float(np.abs(y).max())
    if peak > 1:
        print(f"note: peak {20 * np.log10(peak):.1f} dBFS, scaled down to avoid clipping")
        y /= peak * 1.01
    pcm = (np.clip(y, -1, 1) * 32767).astype(np.int16)
    with wave.open(a.out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f"wrote {a.out}: {len(y) / SR:.2f}s")
    for j, ratio in click_check(y, joins):
        flag = "POSSIBLE CLICK, move the splice into a quieter dip" if ratio > 4 else "clean"
        print(f"  join at {j:7.3f}s: step ratio {ratio:.1f}  {flag}")


if __name__ == "__main__":
    main()
