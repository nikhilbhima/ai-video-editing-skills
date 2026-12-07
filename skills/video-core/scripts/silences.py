"""Find the real silences in a stretch of speech, so every cut lands inside one.

    python3 silences.py talk.wav 140.0 190.7            # silences between 140.0 s and 190.7 s
    python3 silences.py talk.wav 140.0 190.7 --above 12 --min-ms 70

Transcript word times (whisper.cpp especially) put word ENDS up to a second off; cutting there
clips the last syllable. This measures the waveform instead: RMS in 20 ms windows every 5 ms, the
floor = the 8th percentile, quiet = below floor + `--above` dB. Prints each silence (start, end,
length, deepest point). Cut at the deepest point, or shorten a pause by removing its middle and
keeping 60 to 120 ms on each side. Then re-transcribe the edit and compare word by word.
numpy + ffmpeg only.
"""
import argparse
import subprocess

import numpy as np

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("wav", help="any audio or video file ffmpeg can read")
ap.add_argument("t0", type=float, help="start, seconds")
ap.add_argument("t1", type=float, help="end, seconds")
ap.add_argument("--above", type=float, default=12.0, help="dB above the floor that still counts as quiet (default 12)")
ap.add_argument("--min-ms", type=float, default=70, help="shortest silence to list (default 70 ms)")
a = ap.parse_args()

SR = 48000
raw = subprocess.run(
    ["ffmpeg", "-v", "error", "-ss", str(a.t0), "-t", str(a.t1 - a.t0), "-i", a.wav, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
    capture_output=True,
).stdout
x = np.frombuffer(raw, dtype=np.float32)
hop, win = int(0.005 * SR), int(0.020 * SR)
n = max(0, (len(x) - win) // hop)
rms = np.array([np.sqrt(np.mean(x[i * hop : i * hop + win] ** 2) + 1e-12) for i in range(n)])
db = 20 * np.log10(rms + 1e-9)
floor = np.percentile(db, 8)
thr = floor + a.above
quiet = db < thr
out = []
i = 0
while i < n:
    if quiet[i]:
        j = i
        while j < n and quiet[j]:
            j += 1
        dur = (j - i) * 0.005
        if dur * 1000 >= a.min_ms:
            k = i + int(np.argmin(db[i:j]))
            out.append((a.t0 + i * 0.005 + 0.010, a.t0 + j * 0.005 + 0.010, a.t0 + k * 0.005 + 0.010, dur))
        i = j
    else:
        i += 1
print(f"# floor {floor:.1f} dB, threshold {thr:.1f} dB, {len(out)} silences >= {a.min_ms:.0f} ms")
for s, e, k, d in out:
    print(f"{s:8.3f} {e:8.3f}  dur {d:5.3f}  deepest {k:8.3f}")
