#!/usr/bin/env python3
"""Can the sound effects be heard over the music? You can't listen, so measure.

Builds the same stems mix.py builds from the timeline JSON, then for every
effect compares its own sound with the music (and any voice) playing under it,
in the 0.2 s around the moment it lands. Effects that land together (within
25 ms) are judged as one moment, the way they are heard.

A sound is heard when it pokes out of the music in at least one part of the
spectrum, so each moment is judged in its best octave between 300 Hz and
9.6 kHz (a phone speaker plays little below 300). More than 10 dB under the
music even there, it is buried: nobody will hear it. 6 to 10 dB under is
faint. Level with the music or above, it reads. Two more numbers are printed
for each: the difference from 800 to 4500 Hz, where the ear is sharpest, and
above 300 Hz as a whole. A moment whose own energy is mostly under 300 Hz is
flagged too: on a phone it is silent however loud it is. These are level
differences, not a model of hearing: they catch what is clearly lost, and the
user's ears still make the last call.

Then the whole mix: loudness, range and true peak after mix.py's loudness
step, the moments its limiter had to hold, how much of the energy sits under
300 Hz, the worst half second of low-mid build-up (150 to 300 Hz), and what is
lost when a phone folds the mix to mono.

Usage:
  python3 mixcheck.py src/data/timeline.json
  python3 mixcheck.py src/data/timeline.json --json out/mixcheck.json --all
Fixes, in the order to try them: add a recorded layer with highs to the effect
("layers" in mix.py), mark the big moments "dip": true so the music steps back,
raise the effect's gain, or thin the music there.
Needs: python3, numpy, ffmpeg. Lives next to mix.py.
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mix  # noqa: E402

SR = mix.SR
BANDS = {"full": (0, SR / 2), "ear": (800, 4500), "phone": (300, SR / 2)}
OCTAVES = [(300, 600), (600, 1200), (1200, 2400), (2400, 4800), (4800, 9600)]
TOGETHER = 0.025


def power(seg):
    """Energy per frequency of a stereo slice (both channels added). The slice is
    weighted flat with short faded ends, so a click near the start counts in full."""
    k = min(len(seg) // 4, SR // 200)
    w = np.ones(len(seg))
    if k > 1:
        ramp = 0.5 - 0.5 * np.cos(np.pi * np.arange(k) / k)
        w[:k], w[-k:] = ramp, ramp[::-1]
    w = w[:, None]
    P = (np.abs(np.fft.rfft(seg.astype(np.float64) * w, axis=0)) ** 2).sum(1)
    return P, np.fft.rfftfreq(len(seg), 1 / SR)


def db(a, b):
    return 10 * np.log10((a + 1e-30) / (b + 1e-30))


def word(d):
    return "reads" if d >= 0 else "ok" if d >= -6 else "faint" if d >= -10 else "BURIED"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("timeline")
    ap.add_argument("--json", help="also write every number to this file")
    ap.add_argument("--all", action="store_true", help="list every effect, not only the buried and faint ones")
    ap.add_argument("--before", type=float, default=0.02, help="seconds measured before the moment (default 0.02)")
    ap.add_argument("--after", type=float, default=0.18, help="seconds measured after the moment (default 0.18)")
    a = ap.parse_args()
    spec = json.load(open(a.timeline, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(a.timeline))
    b = mix.build(spec, base)
    under = b["music"] + b["voices"]
    n = len(under)
    silent = 10 ** (-70 / 10)

    # effects that land together are one moment
    moments = []
    for p in sorted((p for p in b["placed"] if p["kind"] != "voice" and p["start"] is not None and len(p["sound"])),
                    key=lambda p: p["t"]):
        if moments and p["t"] - moments[-1][0]["t"] <= TOGETHER:
            moments[-1].append(p)
        else:
            moments.append([p])

    rows = []
    for group in moments:
        t = group[0]["t"]
        i0, i1 = max(0, int((t - a.before) * SR)), min(n, int((t + a.after) * SR))
        if i1 - i0 < SR // 50:
            continue
        own = np.zeros((i1 - i0, 2), dtype=np.float32)
        s0 = min(p["start"] for p in group)
        s1 = max(p["start"] + len(p["sound"]) for p in group)
        whole = np.zeros((s1 - s0, 2), dtype=np.float32)
        for p in group:
            whole[p["start"] - s0:p["start"] - s0 + len(p["sound"])] += p["sound"]
        lo, hi = max(i0, s0), min(i1, s1)
        if hi > lo:
            own[lo - i0:hi - i0] = whole[lo - s0:hi - s0]
        Pf, f = power(own)
        Pm, _ = power(under[i0:i1])
        Pw, fw = power(whole)
        lead = max(group, key=lambda p: float((p["sound"].astype(np.float64) ** 2).sum()))
        extra = sum(len(p["files"]) for p in group) - 1
        row = {"t": round(t, 3), "file": lead["files"][0], "with": extra,
               "bass_only": bool(Pw[fw < 300].sum() / (Pw.sum() + 1e-30) > 0.7),
               "music_under": bool(Pm.sum() / len(own) > silent)}
        for name, (f0, f1) in BANDS.items():
            k = (f >= f0) & (f < f1)
            row[name] = round(float(db(Pf[k].sum(), Pm[k].sum())), 1)
        octs = [float(db(Pf[(f >= f0) & (f < f1)].sum(), Pm[(f >= f0) & (f < f1)].sum())) for f0, f1 in OCTAVES]
        j = int(np.argmax(octs))
        row["best"], row["best_band"] = round(octs[j], 1), f"{OCTAVES[j][0]}-{OCTAVES[j][1]}"
        rows.append(row)

    judged = [r for r in rows if r["music_under"]]
    buried = [r for r in judged if r["best"] < -10]
    faint = [r for r in judged if -10 <= r["best"] < -6]
    bass = [r for r in rows if r["bass_only"]]
    med = lambda k: float(np.median([r[k] for r in judged])) if judged else float("nan")

    n_fx = sum(len(g_) for g_ in moments)
    print(f"{n_fx} effects landing at {len(rows)} moments, {len(judged)} with music under them")
    print(f"  effect against music, middle value: {med('best'):+.1f} dB in its best octave, {med('ear'):+.1f} dB at 800 to 4500 Hz, "
          f"{med('phone'):+.1f} dB above 300 Hz")
    print(f"  {'CHECK' if buried else 'OK'}: {len(buried)} buried (more than 10 dB under the music even in their best octave), "
          f"{len(faint)} faint (6 to 10 dB under)")
    print(f"  {'CHECK' if bass else 'OK'}: {len(bass)} are mostly bass (over 70% of their energy under 300 Hz): a phone speaker won't play them")

    kinds = {}
    for r in judged:
        kinds.setdefault(r["file"], []).append(r)
    print("\n  by sound (how many, middle value in the best octave, at 800 to 4500 Hz, the worst one):")
    for name, rs in sorted(kinds.items(), key=lambda kv: np.median([r["best"] for r in kv[1]])):
        e = np.median([r["best"] for r in rs])
        ear = np.median([r["ear"] for r in rs])
        tag = " bass-only" if all(r["bass_only"] for r in rs) else ""
        lay = " +more" if any(r["with"] for r in rs) else ""
        print(f"    {name:22} x{len(rs):<3} {e:+6.1f} dB  {ear:+6.1f} dB  worst {min(r['best'] for r in rs):+6.1f}  {word(e)}{tag}{lay}")

    show = rows if a.all else buried + faint
    if show:
        print("\n  " + ("every effect:" if a.all else "buried and faint, by time:"))
        for r in sorted(show, key=lambda r: r["t"]):
            note = "" if r["music_under"] else "  (no music under it)"
            print(f"    {r['t']:7.2f}s  {r['file']:22} {r['best']:+6.1f} dB at {r['best_band']:>9} Hz  {word(r['best']) if r['music_under'] else '-'}{note}")

    mixed = under + b["fx"]
    out, info = mix.finish(mixed, float(spec.get("loudness", {}).get("I", -14)), float(spec.get("loudness", {}).get("TP", -1.5)))
    P, f = power(out)
    low = float(P[f < 300].sum() / P.sum())
    half = SR // 2
    worst, worst_t = 0.0, 0.0
    for i in range(0, len(out) - half + 1, half):
        Ps, fs = power(out[i:i + half])
        if Ps.sum() / half > silent:
            s = float(Ps[(fs >= 150) & (fs < 300)].sum() / Ps.sum())
            if s > worst:
                worst, worst_t = s, i / SR
    o = out.astype(np.float64)
    mono_loss = float(db((((o[:, 0] + o[:, 1]) / 2) ** 2).mean(), ((o ** 2).sum(1) / 2).mean()))
    print(f"\nthe whole mix: {info['I']:.1f} LUFS, range {info['LRA']:.1f} LU, true peak {info['TP']:.1f} dBFS "
          f"(the sum came in at {info['in']:.1f} LUFS, moved {info['gain']:+.1f} dB)")
    if info["limited"]:
        deep = min(info["limited"], key=lambda h: h[1])
        hot = [h for h in info["limited"] if h[1] < -4]
        print(f"  {'CHECK' if hot else 'OK'}: the limiter held {len(info['limited'])} moments, the deepest {deep[1]:.1f} dB at {deep[0]:.2f}s"
              + ("; more than 4 dB flattens a hit" if hot else ""))
    else:
        print("  OK: no peak needed holding")
    print(f"  {'CHECK' if low > 0.7 else 'OK'}: {low * 100:.0f}% of the energy is under 300 Hz (the part a phone drops)")
    print(f"  {'CHECK' if worst > 0.3 else 'OK'}: worst low-mid half second (150 to 300 Hz): {worst * 100:.0f}% at {worst_t:.1f}s")
    print(f"  {'CHECK' if mono_loss < -1.5 else 'OK'}: folding to mono loses {-mono_loss:.1f} dB")

    if a.json:
        os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
        json.dump({"effects": rows, "buried": len(buried), "faint": len(faint), "bass_only": len(bass),
                   "median": {k: med(k) for k in list(BANDS) + ["best"]}, "mix": {k: v for k, v in info.items() if k != "curve"},
                   "under_300_share": low, "worst_lowmid_share": worst, "worst_lowmid_at": worst_t, "mono_loss_db": mono_loss},
                  open(a.json, "w"), indent=1)
        print(f"\nnumbers in {a.json}")


if __name__ == "__main__":
    main()
