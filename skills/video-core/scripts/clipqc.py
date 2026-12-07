#!/usr/bin/env python3
"""The numbers check on a finished cut, before anyone watches it: file specs, loudness, frozen
picture, black frames, flash cuts, dead air and clipped samples. Prints one line per check, each
marked ok or LOOK.

A freeze is the thing viewers catch first in a talk clip (a held frame mid-sentence reads as the
clip ending early), and a render hides it: captions and graphics keep moving over a frozen plate.
So measure it on the picture under the graphics: pass --region for the speaker's face (fractions
of the frame), or run it on the plate itself. A 24 fps source on a 30 fps timeline repeats one
frame in five, so one repeated frame is normal; two in a row is a freeze.

Usage:
  python3 clipqc.py out/final.mp4
  python3 clipqc.py out/final.mp4 --region 0.2,0.1,0.6,0.35 --hold-from 51.35 --voice-to 51.9
  python3 clipqc.py edit/plate.mp4 --no-audio            # the plate alone, every frame
options:
  --region x,y,w,h   part of the frame to watch for freezes (fractions; default the whole frame)
  --hold-from T      freezes from T on are the end card's hold, not a fault (default: none)
  --voice-to T       dead air is looked for only before T (default: the whole file)
  --still N          a run of N or more repeated frames is a freeze (default 2)
  --json             print the measurements as JSON

Needs: python3, numpy, ffmpeg and ffprobe.
"""
import argparse, json, re, subprocess, sys
import numpy as np


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration,size,bit_rate:stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt,"
                        "color_primaries,color_transfer,color_space,sample_rate,channels",
                        "-of", "json", path], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def loudness(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    tail = r.stderr[r.stderr.rfind("Summary:"):]
    get = lambda k: float(re.search(k + r":\s+(-?[\d.]+|-inf)", tail).group(1).replace("-inf", "-200"))
    return {"lufs": get("I"), "lra": get("LRA"), "true_peak": get("Peak")}


def frames(path, w=72, h=128):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={w}:{h}:flags=area,format=gray",
                        "-f", "rawvideo", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w).astype(np.float32)


def audio(path, ch, sr=48000):
    """samples as (n, channels): no downmix, so a clipped channel shows as clipped"""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ar", str(sr), "-f", "f32le", "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, ch), sr


def runs(mask):
    """(start, length) of each run of True"""
    out, i, n = [], 0, len(mask)
    while i < n:
        if mask[i]:
            j = i
            while j < n and mask[j]: j += 1
            out.append((i, j - i)); i = j
        else:
            i += 1
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--region", default="0,0,1,1")
    ap.add_argument("--hold-from", type=float, default=None)
    ap.add_argument("--voice-to", type=float, default=None)
    ap.add_argument("--still", type=int, default=2)
    ap.add_argument("--no-audio", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    info = probe(a.video)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    au = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    num, den = map(int, v["r_frame_rate"].split("/")); fps = num / den
    dur = float(info["format"]["duration"])
    rep, lines = {"duration": dur, "fps": fps, "size": [v["width"], v["height"]]}, []
    ok = lambda good, text: lines.append(("ok  " if good else "LOOK") + "  " + text)

    tags = (v.get("color_primaries"), v.get("color_transfer"), v.get("color_space"))
    ok(v["pix_fmt"] == "yuv420p", f"{v['width']}x{v['height']} {v['codec_name']} {v['pix_fmt']} {fps:.3f} fps, {dur:.2f} s, "
       f"{int(info['format']['size']) / 1e6:.0f} MB, {int(info['format'].get('bit_rate', 0)) / 1e6:.1f} Mb/s")
    ok(tags == ("bt709", "bt709", "bt709"), f"colour tags {tags} (bt709 throughout plays the same everywhere)")

    # picture
    x, y, w, h = map(float, a.region.split(","))
    f = frames(a.video)
    H, W = f.shape[1:]
    reg = f[:, int(y * H):int((y + h) * H), int(x * W):int((x + w) * W)]
    diff = np.abs(np.diff(reg, axis=0)).mean(axis=(1, 2))
    still = runs(diff < 0.05)  # a run of k zero diffs = k + 1 identical frames
    frozen = [(s, k) for s, k in still if k >= a.still and (a.hold_from is None or (s + 1) / fps < a.hold_from)]
    rep["freezes"] = [[round((s + 1) / fps, 3), k + 1] for s, k in frozen]
    ok(not frozen, "no frozen picture" + ("" if a.hold_from is None else f" before the hold at {a.hold_from:.2f} s")
       + ("" if not frozen else ": " + ", ".join(f"{t:.2f} s ({n} frames)" for t, n in rep["freezes"][:12])))
    luma = f.mean(axis=(1, 2))
    black = [(s, k) for s, k in runs(luma < 16) if k >= 2]
    tail = black[-1] if black and sum(black[-1]) == len(luma) else None  # a fade to black at the very end is an ending
    black = [b for b in black if b != tail]
    rep["black"] = [[round(s / fps, 3), k] for s, k in black]
    ok(not black, "no black frames" + ("" if not black else ": " + ", ".join(f"{t:.2f} s ({n})" for t, n in rep["black"][:12]))
       + ("" if not tail else f" (ends on black for the last {tail[1] / fps:.2f} s)"))
    full = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2))
    cuts = [i + 1 for i in range(len(full)) if full[i] > 28 and full[i] > 3 * np.median(full[max(0, i - 6):i + 7])]
    flashes = [(c0, c1) for c0, c1 in zip(cuts, cuts[1:]) if c1 - c0 < round(0.25 * fps)]
    rep["cuts"] = [round(c / fps, 3) for c in cuts]
    ok(not flashes, f"{len(cuts)} hard cuts" + ("" if not flashes else "; shots under 0.25 s: "
       + ", ".join(f"{c0 / fps:.2f}-{c1 / fps:.2f} s" for c0, c1 in flashes)))
    # one odd frame: a jump into it and a jump out of it, back to back (a wrong crop on the first frame
    # of a shot, or a stray frame of another camera on a cut). Graphics over it hide it from the cut test.
    spike = lambda i: full[i] > max(8.0, 5 * np.median(full[max(0, i - 15):i + 16]))
    odd = [i for i in range(1, len(full)) if spike(i - 1) and spike(i) and (a.hold_from is None or i / fps < a.hold_from)]
    rep["odd_frames"] = [round(i / fps, 3) for i in odd]
    ok(not odd, "no single odd frame" + ("" if not odd else ": " + ", ".join(f"{i / fps:.2f} s (frame {i})" for i in odd)))

    # sound
    if au and not a.no_audio:
        L = loudness(a.video); rep.update(L)
        ok(-15 <= L["lufs"] <= -13, f"loudness {L['lufs']:.1f} LUFS (target -14), true peak {L['true_peak']:.1f} dBTP, LRA {L['lra']:.1f} LU")
        ok(L["true_peak"] <= -1.0, "true peak under -1 dBTP" if L["true_peak"] <= -1 else f"true peak {L['true_peak']:.1f} dBTP: a phone's encoder may clip it")
        st, sr = audio(a.video, int(au["channels"]))
        clip = int((np.abs(st) >= 0.999).sum()); rep["clipped_samples"] = clip
        ok(clip == 0, f"{clip} clipped samples")
        s = st.mean(axis=1)
        hop = sr // 20
        db = 20 * np.log10(np.sqrt(np.mean(s[:len(s) // hop * hop].reshape(-1, hop) ** 2, axis=1)) + 1e-9)
        end = len(db) if a.voice_to is None else int(a.voice_to * 20)
        quiet = [(i, k) for i, k in runs(db[:end] < -50) if k >= 12 and i > 0]
        rep["dead_air"] = [[i / 20, k / 20] for i, k in quiet]
        ok(not quiet, "no dead air" + ("" if not quiet else ": " + ", ".join(f"{i / 20:.2f} s for {k / 20:.2f} s" for i, k in quiet)))
        first = next((i / 20 for i, d in enumerate(db) if d > -40), None)
        ok(first is not None and first < 0.3, f"sound starts at {first:.2f} s" if first is not None else "no sound found")
        ok(db[-1] < -40, f"last 50 ms at {db[-1]:.0f} dBFS (should fade to silence)")
    print(json.dumps(rep, indent=1) if a.json else "\n".join(lines))


if __name__ == "__main__":
    sys.exit(main())
