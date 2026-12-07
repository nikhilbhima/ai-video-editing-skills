#!/usr/bin/env python3
"""Study a reference film the way an editor would: download it (720p is
plenty), then a contact sheet, its cuts and shot lengths, and its loudness
second by second (when does the drop land? how long does each beat hold?).

Works with YouTube, X post links and most video pages (via yt-dlp), or a local file.
Only for studying: never re-upload someone else's film or put it in yours.

Usage:
  python3 study.py "https://www.youtube.com/watch?v=..." refs/
  python3 study.py https://x.com/someone/status/123 refs/ --fps 4
  python3 study.py refs/some-film.mp4 refs/
  python3 study.py --search "linear launch video" --n 6   # list candidates, no download

Needs: python3, ffmpeg, yt-dlp (for URLs), numpy; Pillow for labels.
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def ytdlp():
    exe = shutil.which("yt-dlp")
    if not exe:
        sys.exit("yt-dlp is not installed. Ask the user first, then: macOS `brew install yt-dlp`, "
                 "Windows `winget install yt-dlp.yt-dlp`, Linux `pipx install yt-dlp`.")
    return exe


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", nargs="?", help="URL or local video file")
    ap.add_argument("outdir", nargs="?", default="refs")
    ap.add_argument("--fps", type=float, default=2.0, help="frames per second on the sheet")
    ap.add_argument("--search", help="search YouTube and list results instead")
    ap.add_argument("--n", type=int, default=6, help="how many search results")
    a = ap.parse_args()
    if a.search:
        exe = ytdlp()
        subprocess.run([exe, "--flat-playlist", "--print", "%(id)s | %(title)s | %(duration)s s | %(view_count)s views",
                        f"ytsearch{a.n}:{a.search}"])
        return
    if not a.src:
        ap.error("give a URL or a file")
    os.makedirs(a.outdir, exist_ok=True)
    if os.path.exists(a.src):
        video = a.src
    else:
        exe = ytdlp()
        info = subprocess.run([exe, "--no-playlist", "--print", "%(id)s|%(title)s|%(duration)s|%(view_count)s", "--skip-download", a.src],
                              capture_output=True, text=True)
        if info.returncode:
            sys.exit("yt-dlp could not read that link:\n" + info.stderr[-400:])
        vid, title, dur, views = (info.stdout.strip().splitlines() or ["?|?|?|?"])[0].split("|", 3)
        print(f"{title}  ({dur} s, {views} views)", flush=True)
        tmpl = os.path.join(a.outdir, "%(id)s.%(ext)s")
        r = subprocess.run([exe, "--no-playlist", "-f", "bv*[height<=720]+ba/b[height<=720]/b", "--merge-output-format", "mp4",
                            "-o", tmpl, a.src])
        if r.returncode:
            sys.exit("download failed")
        hits = sorted(glob.glob(os.path.join(a.outdir, f"{vid}.*")))
        video = next((h for h in hits if h.endswith(".mp4")), hits[0] if hits else None)
        if not video:
            sys.exit("could not find the downloaded file")
        print("saved", video, flush=True)
    base = os.path.splitext(os.path.basename(video))[0]
    sheet = os.path.join(a.outdir, f"{base}-sheet.jpg")
    subprocess.run([sys.executable, os.path.join(HERE, "filmsheet.py"), video, sheet, "--fps", str(a.fps)])
    print(f"\nOpen {sheet} and read it with the cut list: where is the hook, the drop, the end card; how long does each line hold?")


if __name__ == "__main__":
    main()
