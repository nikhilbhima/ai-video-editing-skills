#!/usr/bin/env python3
"""Turn a mastered film into the files people actually post:

  <name>-x.mp4         for X / LinkedIn / YouTube: H.264 High, crf 15, AAC 256k,
                       48 kHz, a keyframe every 2 s, +faststart (plays while loading)
  <name>-site.mp4      for a website hero with sound: 1600 px wide, crf 26
  <name>-site-muted.mp4  the same without audio, for an autoplaying loop
  <name>-poster.jpg    the cover frame: by default 1.5 s in, where the hook is on
                       screen (X and sites show it before anyone presses play)

Usage:
  python3 deliver.py out/film-master.mp4 out/deliver --name launch
  python3 deliver.py out/film-master.mp4 out/deliver --poster-at 2.0
  options: --site-width 1600  --site-crf 26  --x-crf 15

A Remotion render is full range (yuvj420p): both video files are converted to TV range and
tagged BT.709, so blacks and colours stay put after X or a browser re-encodes them
(`-pix_fmt yuv420p` alone leaves the data full range and the file tagged full).

Prints each file's size, the X file's colour range and its loudness.
Needs: python3, ffmpeg.
"""
import argparse
import json
import os
import re
import subprocess
import sys


def ff(args):
    try:
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", *args], capture_output=True, text=True)
    except FileNotFoundError:
        sys.exit("ffmpeg is not on PATH. Run scripts/doctor.mjs.")
    if r.returncode:
        sys.exit("ffmpeg failed:\n" + r.stderr[-500:])


def size(p):
    b = os.path.getsize(p)
    return f"{b / 1e6:.1f} MB" if b >= 1e6 else f"{b / 1e3:.0f} KB"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("master")
    ap.add_argument("outdir")
    ap.add_argument("--name", help="base name (default: master's name without -master)")
    ap.add_argument("--poster-at", type=float, default=1.5, help="seconds for the poster frame (default 1.5, the hook)")
    ap.add_argument("--site-width", type=int, default=1600)
    ap.add_argument("--site-crf", type=int, default=26)
    ap.add_argument("--x-crf", type=int, default=15)
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    name = a.name or re.sub(r"-?master$", "", os.path.splitext(os.path.basename(a.master))[0]) or "film"
    pr = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                         "format=duration:stream=codec_type,codec_name,sample_rate,pix_fmt,color_range",
                         "-of", "json", a.master], capture_output=True, text=True)
    try:
        info = json.loads(pr.stdout)
        dur = float(info["format"]["duration"])
    except (ValueError, KeyError, TypeError):
        sys.exit(f"ffprobe could not read {a.master}")
    aud = next((st for st in info.get("streams", []) if st.get("codec_type") == "audio"), None)
    has_audio = aud is not None
    # a master from master.py already has 256k AAC at 48 kHz with its true peak checked:
    # copy it untouched (re-encoding AAC can push the peak back up)
    copy_audio = has_audio and aud.get("codec_name") == "aac" and str(aud.get("sample_rate")) == "48000"
    vid = next((st for st in info.get("streams", []) if st.get("codec_type") == "video"), {})
    full = str(vid.get("pix_fmt", "")).startswith("yuvj") or vid.get("color_range") == "pc"
    to_tv = ":in_range=pc:out_range=tv" if full else ""
    tags = ["-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]

    x = os.path.join(a.outdir, f"{name}-x.mp4")
    audio = (["-c:a", "copy"] if copy_audio else ["-c:a", "aac", "-b:a", "256k", "-ar", "48000"]) if has_audio else ["-an"]
    ff(["-i", a.master, "-vf", f"scale=iw:ih{to_tv},format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", str(a.x_crf),
        "-profile:v", "high", *tags, "-g", "60", *audio, "-movflags", "+faststart", x])

    site = os.path.join(a.outdir, f"{name}-site.mp4")
    site_audio = (["-c:a", "copy"] if copy_audio else ["-c:a", "aac", "-b:a", "128k"]) if has_audio else ["-an"]
    ff(["-i", a.master, "-vf", f"scale={a.site_width}:-2{to_tv},format=yuv420p", "-c:v", "libx264", "-preset", "slow",
        "-crf", str(a.site_crf), *tags, "-g", "60", "-keyint_min", "30", *site_audio, "-movflags", "+faststart", site])

    muted = os.path.join(a.outdir, f"{name}-site-muted.mp4")
    ff(["-i", site, "-c:v", "copy", "-an", "-movflags", "+faststart", muted])

    poster = os.path.join(a.outdir, f"{name}-poster.jpg")
    at = min(a.poster_at, max(0.0, dur - 0.1))
    ff(["-ss", str(at), "-i", a.master, "-frames:v", "1", "-vf", f"scale={a.site_width}:-2", "-q:v", "3", poster])

    for p in (x, site, muted, poster):
        print(f"{p}  {size(p)}")
    rng = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=color_range",
                          "-of", "csv=p=0", x], capture_output=True, text=True).stdout.strip()
    print(f"X file colour range: {rng}" + (" (converted from full range)" if full else ""))
    if has_audio:
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", x, "-af", "ebur128=peak=true", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        s = r[r.rfind("Summary"):]
        vals = re.findall(r"(I|LRA|Peak):\s+(-?[\d.]+|-inf)\s+(\w+)", s)
        print("X file loudness: " + "  ".join(f"{k} {v} {u}" for k, v, u in vals))
    if os.path.getsize(x) > 512e6:
        print("warning: the X file is over 512 MB; raise --x-crf")


if __name__ == "__main__":
    main()
