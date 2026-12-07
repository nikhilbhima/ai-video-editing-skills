#!/usr/bin/env python3
"""Music takes from ElevenLabs Music, built from a composition plan, with checks that save a wasted round
trip: the plan is validated before any request, so a bad plan never reaches the API.

What it checks first (limits from the ElevenLabs API reference):
  - every section is 3,000 to 120,000 ms (below 3,000 ElevenLabs answers HTTP 422; nothing is charged, but
    the take is lost);
  - the whole plan is at most 600 s (the API's limit for a prompt; no separate plan limit is documented);
  - every section has a name (1 to 100 characters), both style lists, and "lines" (an empty list for an
    instrumental; at most 30 lines of 200 characters).

plan.json is one plan or a list of plans (one take each):
  {"name": "D-cinematic",
   "positive_global_styles": ["dark hybrid trailer score", "120 BPM", "instrumental"],
   "negative_global_styles": ["vocals", "choir"],
   "sections": [
     {"section_name": "Build", "duration_ms": 5000, "positive_local_styles": ["low strings ostinato"],
      "negative_local_styles": ["melody"], "lines": []},
     {"section_name": "Rush", "duration_ms": 3000, "positive_local_styles": ["snare roll building to the hit"],
      "negative_local_styles": [], "lines": []},
     {"section_name": "Impact", "duration_ms": 4500, "positive_local_styles": ["one massive low impact",
      "everything else stops"], "negative_local_styles": ["drums"], "lines": []}]}

This sends a "sections" plan, which the API runs on its default model, music_v1, with
respect_sections_durations on. The lengths are sometimes honoured and sometimes not: an impact asked for at
8.0 s landed at 8.027 s, and a drop asked for at 3.5 s came at 7.4 s. Always measure the take (beatgrid.py,
onsets.py) and put the picture on what it measures. (The newer music_v2 and music_v2_5 models take a
different plan, "chunks", and the reference says they always enforce durations; this script does not send
that format yet.)

Takes that already exist are skipped, so re-running never pays twice. Extra takes of one plan are written
as <name>-2.mp3, <name>-3.mp3 ...

Usage:
  python3 music.py plan.json audio/takes/
  python3 music.py plan.json audio/takes/ --takes 2 --format mp3_44100_192
  python3 music.py plan.json --check            # validate only, no key needed

Key: ELEVENLABS_API_KEY (never printed).
Needs: python3 (ffprobe, if installed, for the measured length of each take).
"""
import argparse
import json
import os
import shutil
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

UA = "ai-video-editing-skills-music/1.0"
URL = "https://api.elevenlabs.io/v1/music"
MIN_SECTION_MS, MAX_SECTION_MS, MAX_TOTAL_MS = 3000, 120_000, 600_000


# ---------- HTTPS with a fallback CA bundle (python.org builds ship without one)

def urlopen(req, timeout=600):
    try:
        return urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.HTTPError:
        raise
    except urllib.error.URLError as e:
        if "CERTIFICATE_VERIFY_FAILED" not in str(e.reason):
            raise
    ctx = None
    try:
        import certifi  # type: ignore
        ctx = ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        if os.path.exists("/etc/ssl/cert.pem"):
            ctx = ssl.create_default_context(cafile="/etc/ssl/cert.pem")
    if ctx is None:
        sys.exit("HTTPS certificate check failed. On a python.org install run 'Install Certificates.command' "
                 "in the Python folder, or `pip install certifi`.")
    return urllib.request.urlopen(req, timeout=timeout, context=ctx)


def key(name):
    v = os.environ.get(name, "").strip()
    if not v:
        sys.exit(f"{name} is not set. Set it in your shell (export {name}=...) and run again. It is never printed.")
    return v


# ---------- the plan

def check(plan, where):
    """Return a list of problems with one plan; empty means it can be sent."""
    bad = []
    if not isinstance(plan.get("name"), str) or not plan["name"].strip():
        bad.append(f"{where}: give the plan a \"name\" (it becomes the file name)")
    for k in ("positive_global_styles", "negative_global_styles"):
        if not isinstance(plan.get(k, []), list):
            bad.append(f"{where}: {k} must be a list")
    secs = plan.get("sections")
    if not isinstance(secs, list) or not secs:
        return bad + [f"{where}: \"sections\" must be a non-empty list"]
    total = 0
    for i, s in enumerate(secs):
        name = s.get("section_name") or ""
        label = name or f"section {i + 1}"
        if not 1 <= len(name) <= 100:
            bad.append(f"{where}: {label} needs a section_name of 1 to 100 characters")
        ms = s.get("duration_ms")
        if not isinstance(ms, int):
            bad.append(f"{where}: section \"{label}\" needs an integer duration_ms")
            continue
        total += ms
        if ms < MIN_SECTION_MS:
            bad.append(f"{where}: section \"{label}\" is {ms} ms; ElevenLabs needs at least {MIN_SECTION_MS} ms "
                       f"(it answers HTTP 422). Merge it into its neighbour or lengthen it.")
        elif ms > MAX_SECTION_MS:
            bad.append(f"{where}: section \"{label}\" is {ms} ms; the most a section can be is {MAX_SECTION_MS} ms. "
                       f"Split it.")
        lines = s.get("lines")
        if not isinstance(lines, list):
            bad.append(f"{where}: section \"{label}\" needs \"lines\" (an empty list [] for an instrumental)")
        elif len(lines) > 30 or any(len(str(l)) > 200 for l in lines):
            bad.append(f"{where}: section \"{label}\": at most 30 lines of 200 characters")
        for k in ("positive_local_styles", "negative_local_styles"):
            if not isinstance(s.get(k), list):
                bad.append(f"{where}: section \"{label}\": {k} must be a list (it may be empty)")
    if total > MAX_TOTAL_MS:
        bad.append(f"{where}: the plan is {total / 1000:.1f} s; keep it under {MAX_TOTAL_MS // 1000} s")
    return bad


def length(path):
    if not shutil.which("ffprobe"):
        return ""
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    try:
        return f"{float(r.stdout.strip()):.2f} s"
    except ValueError:
        return "unreadable"


def chunks(plan):
    """The same plan in the music_v2 / music_v2_5 shape ("chunks"). The first chunk's styles set the tone and
    genre, so it carries the global styles too; later chunks carry only their own changes."""
    out = []
    for i, s in enumerate(plan["sections"]):
        text = f"[{s['section_name']}]" + ("\n" + "\n".join(s["lines"]) if s["lines"] else "")
        pos = (plan.get("positive_global_styles", []) if i == 0 else []) + s["positive_local_styles"]
        neg = (plan.get("negative_global_styles", []) if i == 0 else []) + s["negative_local_styles"]
        out.append({"text": text, "duration_ms": s["duration_ms"], "positive_styles": pos, "negative_styles": neg})
    return {"chunks": out}


def generate(plan, path, fmt, k, model):
    if model == "music_v1":
        body = {"composition_plan": {kk: v for kk, v in plan.items() if kk != "name"}, "respect_sections_durations": True}
    else:
        body = {"composition_plan": chunks(plan), "model_id": model}
    req = urllib.request.Request(f"{URL}?output_format={fmt}", data=json.dumps(body).encode(), method="POST",
                                 headers={"xi-api-key": k, "Content-Type": "application/json", "User-Agent": UA})
    for attempt in range(3):
        try:
            with urlopen(req) as r:
                path.write_bytes(r.read())
            return True
        except urllib.error.HTTPError as e:
            err = e.read().decode("utf-8", "replace")[:800]
            if e.code == 429 and attempt < 2:      # rate limited: nothing was made, safe to wait and retry
                print(f"  rate limited, waiting {10 * (attempt + 1)} s")
                time.sleep(10 * (attempt + 1))
                continue
            print(f"  {path.name}: HTTP {e.code} {err}")
            return False
    return False


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan")
    ap.add_argument("outdir", nargs="?")
    ap.add_argument("--takes", type=int, default=1, help="takes of each plan")
    ap.add_argument("--format", default="mp3_44100_192")
    ap.add_argument("--model", default="music_v2_5", choices=["music_v2_5", "music_v2", "music_v1"],
                    help="v2 and v2.5 always hold the section lengths; v1 only sometimes")
    ap.add_argument("--check", action="store_true", help="validate the plan and stop")
    args = ap.parse_args()

    data = json.loads(Path(args.plan).read_text())
    plans = data if isinstance(data, list) else [data]
    problems = [p for i, plan in enumerate(plans) for p in check(plan, plan.get("name") or f"plan {i + 1}")]
    if problems:
        sys.exit("Not sent, the plan needs fixing:\n  " + "\n  ".join(problems))
    total = [sum(s["duration_ms"] for s in p["sections"]) / 1000 for p in plans]
    print("plan OK: " + ", ".join(f"{p['name']} {t:.1f} s ({len(p['sections'])} sections)" for p, t in zip(plans, total)))
    if args.check:
        return
    if not args.outdir:
        sys.exit("give an output folder, or --check to validate only")

    k = key("ELEVENLABS_API_KEY")
    out = Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)
    ext = "." + args.format.split("_")[0]
    made = []
    for plan in plans:
        for n in range(1, args.takes + 1):
            path = out / f"{plan['name']}{'' if n == 1 else f'-{n}'}{ext}"
            if path.exists() and path.stat().st_size > 1000:
                print(f"{path.name}: already there, skipped")
                made.append(path)
                continue
            print(f"{path.name}: generating ...", flush=True)
            if generate(plan, path, args.format, k, args.model):
                print(f"{path.name}: {length(path)}")
                made.append(path)
    if made:
        S = Path(__file__).resolve().parent
        print("\nNext: measure every take; section lengths are not always honoured.")
        for p in made:
            print(f"  python3 {S / 'beatgrid.py'} {p} 100 160")
            print(f"  python3 {S / 'onsets.py'} {p} 0 {int(max(total)) + 1} 6 --low")


if __name__ == "__main__":
    main()
