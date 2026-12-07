#!/usr/bin/env python3
"""Master a film's sound onto its picture at -14 LUFS (a sound level that sits
well beside other posts; X does not level audio itself) with the true peak
under -1.5 dBTP. The video stream is copied untouched.

The level is set by ONE fixed gain. A mix from mix.py already sits at the
target, so it goes on untouched. If the gain would push peaks over the
ceiling, a limiter holds just those peaks. Nothing rides the level up and
down, so loud moments stay loud. (--loudnorm brings back the old route,
ffmpeg's loudnorm, which turns hits down when the mix is hot.)

Recommended route (sample-exact):
  npx remotion render Film out/film.mp4 --muted ...
  python3 master.py out/film.mp4 out/film-master.mp4 --audio public/audio/mix.wav
With --audio, the mix WAV goes straight onto the muted picture: no extra AAC
round trip inside the render, so hits land where the timeline put them (a mix
rendered inside Remotion and then re-encoded can land ~43 ms late). The audio is
padded or trimmed to the exact video length.

Without --audio it masters the audio already in the file (old route).

The true peak lands under --tp (default -1.5 dBTP) AFTER the AAC encode: the
ceiling before the encode sits 0.5 dB lower, and the encoded file is
measured; a warning is printed if it is still over.

Usage:
  python3 master.py out/film.mp4 out/film-master.mp4 --audio public/audio/mix.wav
  python3 master.py out/film.mp4 out/film-master.mp4 --lufs -16

Prints the result's integrated loudness, range, true peak, and the video and
audio durations.
Needs: python3, ffmpeg, ffprobe.
"""
import argparse
import json
import re
import subprocess
import sys

# AAC encoding adds up to ~0.4 dB of inter-sample peak, so aim 0.5 dB under the
# promised true peak and put the limiter ceiling 0.7 dB under it
HEADROOM = 0.5


def run(cmd, **kw):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, **kw)
    except FileNotFoundError:
        sys.exit(f"{cmd[0]} is not on PATH. Run scripts/doctor.mjs.")


def video_seconds(path):
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
             "stream=nb_read_packets,r_frame_rate,duration", "-of", "json", path])
    s = json.loads(r.stdout or "{}").get("streams") or []
    if not s:
        sys.exit(f"no video stream in {path}")
    num, den = (int(v) for v in s[0]["r_frame_rate"].split("/"))
    frames = int(s[0].get("nb_read_packets") or 0)
    if frames:
        return frames * den / num, frames, num / den
    return float(s[0]["duration"]), None, num / den


def stream_seconds(path, kind):
    r = run(["ffprobe", "-v", "error", "-select_streams", f"{kind}:0", "-show_entries", "stream=duration", "-of", "json", path])
    try:
        return float(json.loads(r.stdout)["streams"][0]["duration"])
    except (ValueError, KeyError, IndexError, TypeError):
        return None


def true_peak(path):
    e = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    s = e[e.rfind("Summary"):]
    vals = re.findall(r"(I|LRA|Peak):\s+(-?[\d.]+|-inf)\s+(\w+)", s)
    peak = next((float(v) for k, v, _ in vals if k == "Peak" and v != "-inf"), None)
    return vals, peak


def ebu(inputs, af):
    """Integrated loudness and true peak of the audio after the filters in `af`."""
    chain = (af + "," if af else "") + "ebur128=peak=true"
    e = run(["ffmpeg", "-hide_banner", "-nostats", *inputs, "-af", chain, "-f", "null", "-"]).stderr
    s = e[e.rfind("Summary"):]
    v = dict(re.findall(r"(I|Peak):\s+(-?[\d.]+)", s))
    if "I" not in v:
        sys.exit("could not measure the audio (is there an audio track?)\n" + e[-400:])
    return float(v["I"]), float(v.get("Peak", 0))


def measure(inputs, af):
    p = run(["ffmpeg", "-hide_banner", *inputs, "-af", af + ":print_format=json", "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p.stderr, re.S)
    if not m:
        sys.exit("could not measure the audio (is there an audio track?)\n" + p.stderr[-400:])
    return json.loads(m.group(0))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", help="rendered film (muted when using --audio)")
    ap.add_argument("dst", help="output master .mp4")
    ap.add_argument("--audio", help="the mix WAV to put on the picture (recommended)")
    ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--tp", type=float, default=-1.5)
    ap.add_argument("--lra", type=float, default=20.0)
    ap.add_argument("--loudnorm", action="store_true", help="the old route: a limiter with make-up gain, then ffmpeg loudnorm")
    a = ap.parse_args()
    norm = f"loudnorm=I={a.lufs}:TP={a.tp - HEADROOM}:LRA={a.lra}"
    CHAIN = f"alimiter=limit={10 ** ((a.tp - HEADROOM - 0.2) / 20):.4f}:attack=3:release=60"

    if a.audio:
        vdur, frames, fps = video_seconds(a.src)
        # pad short audio with silence, cut long audio at the last frame
        fit = f"apad=whole_dur={vdur:.6f},atrim=end={vdur:.6f}"
        src_audio = ["-i", a.audio]
    else:
        vdur, fit, src_audio = None, "", ["-i", a.src]

    if a.loudnorm:
        pre = (fit + "," if fit else "") + CHAIN
        m = measure(src_audio, f"{pre},{norm}")
        second = (f"{pre},{norm}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
                  f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
        was, how = float(m["input_i"]), "old loudnorm route"
    else:
        was, peak_in = ebu(src_audio, fit)
        need = a.lufs - was
        ceiling = a.tp - HEADROOM
        steps = [fit] if fit else []
        if abs(need) <= 0.3 and peak_in <= ceiling + 0.05:
            how = "already at the target, untouched"
        else:
            steps.append(f"volume={need:.2f}dB")
            how = f"one fixed gain of {need:+.1f} dB"
            if peak_in + need > ceiling:
                # hold only the peaks: no make-up gain, and the limiter's own delay taken back out
                steps.append(f"alimiter=limit={10 ** ((ceiling - 0.2) / 20):.4f}:attack=3:release=60:level=false:latency=true")
                how += f", limiter holding peaks up to {peak_in + need - ceiling:.1f} dB over"
        second = ",".join(steps + ["aresample=48000"])

    def encode(chain):
        if a.audio:
            r = run(["ffmpeg", "-v", "error", "-y", "-i", a.src, "-i", a.audio, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                     "-af", chain + f",atrim=end={vdur:.6f}", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-t", f"{vdur:.6f}",
                     "-movflags", "+faststart", a.dst])
        else:
            r = run(["ffmpeg", "-v", "error", "-y", "-i", a.src, "-c:v", "copy", "-af", chain, "-c:a", "aac", "-b:a", "256k",
                     "-movflags", "+faststart", a.dst])
        if r.returncode:
            sys.exit("ffmpeg failed:\n" + r.stderr[-600:])
        return true_peak(a.dst)

    vals, peak = encode(second)
    if not a.loudnorm and peak is not None and peak >= a.tp:
        # the encode pushed a peak over: hold the peaks lower by that much and encode once more
        lower = ceiling - 0.2 - (peak - a.tp) - 0.4
        steps = [st for st in steps if not st.startswith("alimiter")]
        steps.append(f"alimiter=limit={10 ** (lower / 20):.4f}:attack=3:release=60:level=false:latency=true")
        vals, peak = encode(",".join(steps + ["aresample=48000"]))
        how += f"; peaks held {ceiling - lower:.1f} dB lower after the encode came out over"
    vd, ad = stream_seconds(a.dst, "v"), stream_seconds(a.dst, "a")
    print(f"{a.dst}: " + "  ".join(f"{k} {v} {u}" for k, v, u in vals) + f"  (input was {was:.1f} LUFS; {how})")
    if peak is not None and peak >= a.tp:
        print(f"  WARNING: true peak {peak} dBFS is not under {a.tp}; run again with --tp {a.tp - 0.3:.1f}")
    if vd and ad:
        note = "" if abs(vd - ad) < 0.5 / 30 else "  WARNING: audio and video lengths differ"
        print(f"  video {vd:.3f}s, audio {ad:.3f}s{note}")


if __name__ == "__main__":
    main()
