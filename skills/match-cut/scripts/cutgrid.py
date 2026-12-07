#!/usr/bin/env python3
"""Lay a fast run of cuts on the music's beat grid: which frame every picture starts on, how many
pictures the run needs, and (optionally) a shutter tick on every fast cut for mix.py. One clock for
picture and sound, so a cut can never drift off its beat (references/beat-clock.md).

The plan is a list of sections, each "kind:beats":
  hold:2      one picture held for 2 beats (reads as a slow start; never open on it)
  1:4         one picture a beat, for 4 beats
  2:4         eighths: two a beat, for 4 beats
  4:4         sixteenths: four a beat, for 4 beats
  flicker:2   two frames a picture, for 2 beats (the last rush before the hit)
  fit:2       whatever pictures are left (--images) shared evenly over 2 beats
The default is the fast clock: 2:4,4:7,flicker:1 (eighths from the drop, then sixteenths, then a beat of
two-frame flicker; the hit lands on beat 12: 43 pictures, frame 166 at 130 BPM).

Usage:
  python3 cutgrid.py --bpm 130.01                                          # the default plan at 30 fps
  python3 cutgrid.py --bpm 130.01 --first-beat 0 --loop-bars 5 --out film/cuts.json
  python3 cutgrid.py --bpm 119.96 --first-beat 0.026 --images 43 --plan 1:4,2:4,4:4,fit:2 --zero \\
      --ticks film/audio/tick.wav --events-out film/ticks.json
  options: --fps 30  --zero (the first picture starts on frame 0 even if the first beat is a little later)
           --loop-bars 5 (the film's whole length in bars, so a loop restarts on a downbeat)
Take --bpm and --first-beat from beatgrid.py; start the take so the beat you want (the drop) is beat 0,
or pass its time as --first-beat. Prints every section, the hit frame and how many pictures to find.

Needs: python3.
"""
import argparse
import json
import sys

DEFAULT = "2:4,4:7,flicker:1"


def plan(bpm, first_beat, fps=30, spec=DEFAULT, images=None, zero=False):
    B = 60.0 / bpm
    f = lambda beat: round((first_beat + beat * B) * fps)
    secs = []
    for part in spec.split(","):
        kind, beats = part.strip().split(":")
        secs.append((kind, float(beats)))
    fixed = sum(1 if k == "hold" else 0 if k in ("flicker", "fit") else round(int(k) * b) for k, b in secs)
    slots, beat = [], 0.0
    for kind, beats in secs:
        a0, z0 = f(beat), f(beat + beats)
        if kind == "hold":
            slots.append((a0, z0, kind, beat))
        elif kind == "flicker":
            k = a0
            while k < z0:  # two frames each; a lone frame at the end joins the last picture
                d = 2 if z0 - k >= 4 or z0 - k == 2 else z0 - k
                slots.append((k, k + d, kind, beat + (k - a0) / fps / B))
                k += d
        elif kind == "fit":
            if images is None:
                raise ValueError("fit needs --images (how many pictures there are)")
            n = images - fixed - sum(1 for s in slots if s[2] == "flicker")
            if n < 1:
                raise ValueError(f"no pictures left for fit: {images} pictures, {fixed} used before it")
            for i in range(n):
                slots.append((a0 + round(i * (z0 - a0) / n), a0 + round((i + 1) * (z0 - a0) / n), kind, beat + i * beats / n))
        else:
            per = int(kind)
            for i in range(round(per * beats)):
                slots.append((f(beat + i / per), f(beat + (i + 1) / per), f"{per}/beat", beat + i / per))
        beat += beats
    if zero and slots:
        a, z, k, b = slots[0]
        slots[0] = (0, z, k, b)
    out = [{"i": i, "from": a, "dur": z - a, "section": k, "beat": round(b, 3)} for i, (a, z, k, b) in enumerate(slots)]
    return {"fps": fps, "bpm": bpm, "beat_s": round(B, 5), "first_beat": first_beat, "plan": spec,
            "slots": out, "hit_beat": beat, "hit_frame": f(beat), "need_images": len(out)}


def ticks(grid, file, sections=("4/beat", "flicker", "fit")):
    """A shutter tick on every fast cut, rising in pitch and level as the cuts speed up (mix.py events)."""
    fast = [s for s in grid["slots"] if s["section"] in sections]
    ev = []
    for n, s in enumerate(fast):
        u = n / max(1, len(fast) - 1)
        ev.append({"at": round(s["from"] / grid["fps"], 4), "kind": "sfx", "file": file, "align": "onset",
                   "gain": round(-7 + 6 * u, 1), "rate": round(0.85 + 1.15 * u, 3), "hp": 1500, "duck": False})
    return ev


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bpm", type=float, required=True)
    ap.add_argument("--first-beat", type=float, default=0.0)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--plan", default=DEFAULT)
    ap.add_argument("--images", type=int)
    ap.add_argument("--zero", action="store_true")
    ap.add_argument("--loop-bars", type=float)
    ap.add_argument("--out")
    ap.add_argument("--ticks", help="a tick sound to put on every fast cut")
    ap.add_argument("--events-out")
    a = ap.parse_args()
    try:
        g = plan(a.bpm, a.first_beat, a.fps, a.plan, a.images, a.zero)
    except ValueError as e:
        sys.exit(str(e))
    if a.loop_bars:
        g["loop_frames"] = round(a.loop_bars * 4 * g["beat_s"] * a.fps)
        g["loop_note"] = ("the film is exactly this long; play the take's own beats before its drop under the "
                          "last shot so the restart lands on the drop")
    secs = {}
    for s in g["slots"]:
        d = secs.setdefault(s["section"], [s["from"], 0, 0, set()])
        d[1] += 1
        d[2] = s["from"] + s["dur"]
        d[3].add(s["dur"])
    for k, (a0, n, z, durs) in secs.items():
        print(f"{k:9s} frames {a0:4d}-{z:4d}  {n:3d} pictures  {'/'.join(map(str, sorted(durs)))} frames each")
    print(f"hit on beat {g['hit_beat']:g}: frame {g['hit_frame']} ({g['hit_frame'] / a.fps:.3f} s). "
          f"Find {g['need_images']} pictures (plus spares).")
    if any(s["dur"] < 2 for s in g["slots"]):
        print("WARNING: some pictures get 1 frame; under 2 frames a picture does not register. Use fewer pictures or more beats.")
    if a.loop_bars:
        print(f"loop: {a.loop_bars:g} bars = {g['loop_frames']} frames ({g['loop_frames'] / a.fps:.3f} s)")
    if a.out:
        open(a.out, "w").write(json.dumps(g, indent=1))
    if a.ticks:
        ev = ticks(g, a.ticks)
        if a.events_out:
            open(a.events_out, "w").write(json.dumps(ev, indent=1))
        print(f"{len(ev)} ticks, pitch 0.85 -> 2.0, gain -7 -> -1 dB" + (f" -> {a.events_out}" if a.events_out else ""))


if __name__ == "__main__":
    main()
