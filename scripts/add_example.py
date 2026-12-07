#!/usr/bin/env python3
"""Add a finished film to examples/: copy it in, cut a cover, measure it and
write its entry under its skill in examples/README.md, ready to fill in.

Usage:
  python3 scripts/add_example.py FILM.mp4 --skill product-film --slug ui-story \\
      --title "UI story" --look ui-story --poster-at 0.9 --alt "UI story film for an app's new look"

  --skill      the skill folder the film belongs to (skills/<skill>)
  --slug       file name for the video and its cover (lowercase-hyphen)
  --title      the entry's heading
  --look       optional: a look in skills/<skill>/looks/<look>.md
  --poster-at  second of the frame used as the cover (default 1.0); pick one that reads as a thumbnail
  --alt        the cover's alt text
  --url        where the video is watched, if not on this repo's examples release
  --force      replace a video or cover with the same slug

The video goes to examples/media/ (git-ignored: videos are never committed) and the
cover to examples/posters/<slug>.jpg (960 px wide). The entry gets the measured
length, size, frame rate and loudness, plus <!-- fill --> markers for the parts
only the maker knows: what the film is, the numbers worth copying, what made it.
scripts/check.py fails while any marker is left.

Then upload the video to the release (maintainers only):
  gh release upload examples examples/media/<slug>.mp4

Needs: python3, ffmpeg, ffprobe.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = "nikhilbhima/ai-video-editing-skills"
ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"
README = EXAMPLES / "README.md"
FALLBACK_SECTION = "## More styles, skills coming"


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True)


def measure(film):
    probe = json.loads(run([
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration:stream=codec_type,width,height,r_frame_rate",
        "-of", "json", str(film)]).stdout)
    video = next(s for s in probe["streams"] if s["codec_type"] == "video")
    num, den = video["r_frame_rate"].split("/")
    fps = float(num) / float(den)
    info = {
        "duration": float(probe["format"]["duration"]),
        "width": video["width"],
        "height": video["height"],
        "fps": round(fps, 2),
        "lufs": None,
    }
    if any(s["codec_type"] == "audio" for s in probe["streams"]):
        err = subprocess.run(
            ["ffmpeg", "-hide_banner", "-nostats", "-i", str(film),
             "-af", "ebur128", "-f", "null", "-"],
            capture_output=True, text=True).stderr
        found = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
        if found:
            info["lufs"] = float(found[-1])
    return info


def seconds(x):
    return f"{x:.1f}".rstrip("0").rstrip(".") + " s"


def entry(a, info, url):
    facts = [seconds(info["duration"]),
             f"{info['width']} x {info['height']}",
             f"{info['fps']:g} fps"]
    if info["lufs"] is not None:
        facts.append(f"{info['lufs']:.1f} LUFS")
    if a.look:
        style_line = f"- Look: [`{a.look}`](../skills/{a.skill}/looks/{a.look}.md)."
    else:
        style_line = f"- Style: [`{a.skill}`](../skills/{a.skill}/SKILL.md)."
    return "\n".join([
        f"### {a.title}",
        "",
        f'<a href="{url}"><img src="posters/{a.slug}.jpg" width="480" alt="{a.alt}"></a>',
        "",
        "<!-- fill: one or two plain sentences on what the film is -->",
        "",
        f"- {', '.join(facts)}.",
        "- <!-- fill: the numbers worth copying (tempo, drop, beats, time spent, cost) -->",
        "- <!-- fill: Made with: the engine, music, voice and effect sources -->",
        style_line,
        "",
    ])


def insert(readme, skill, block):
    text = readme.read_text()
    heading = f"## {skill}"
    lines = text.split("\n")
    if heading in lines:
        start = lines.index(heading)
        end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
        while end > start and lines[end - 1].strip() == "":
            end -= 1
        lines[end:end] = ["", *block.rstrip("\n").split("\n")]
        text = "\n".join(lines)
    else:
        new = f"{heading}\n\n{block}\n"
        if FALLBACK_SECTION in text:
            text = text.replace(FALLBACK_SECTION, new + FALLBACK_SECTION, 1)
        else:
            text = text.rstrip("\n") + "\n\n" + new
    readme.write_text(text.rstrip("\n") + "\n")


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("film", type=Path)
    p.add_argument("--skill", required=True)
    p.add_argument("--slug", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--look")
    p.add_argument("--poster-at", type=float, default=1.0)
    p.add_argument("--alt")
    p.add_argument("--url")
    p.add_argument("--force", action="store_true")
    a = p.parse_args()

    if not a.film.is_file():
        sys.exit(f"no film at {a.film}")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", a.slug):
        sys.exit("--slug must be lowercase letters, digits and single hyphens")
    if not (ROOT / "skills" / a.skill / "SKILL.md").is_file():
        sys.exit(f"no skill named {a.skill} in skills/")
    if a.look and not (ROOT / "skills" / a.skill / "looks" / f"{a.look}.md").is_file():
        sys.exit(f"no look {a.look} in skills/{a.skill}/looks/")
    a.alt = (a.alt or f"{a.title} film").replace('"', "'")

    media = EXAMPLES / "media" / f"{a.slug}.mp4"
    poster = EXAMPLES / "posters" / f"{a.slug}.jpg"
    for f in (media, poster):
        if f.exists() and not a.force:
            sys.exit(f"{f.relative_to(ROOT)} exists; pick another --slug or pass --force")
    if f"posters/{a.slug}.jpg" in README.read_text() and not a.force:
        sys.exit(f"examples/README.md already has an entry for {a.slug}")

    info = measure(a.film)
    if not 0 <= a.poster_at < info["duration"]:
        sys.exit(f"--poster-at must be inside the film (0 to {info['duration']:.2f} s)")

    media.parent.mkdir(parents=True, exist_ok=True)
    poster.parent.mkdir(parents=True, exist_ok=True)
    if a.film.resolve() != media.resolve():
        shutil.copy2(a.film, media)
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(a.poster_at), "-i", str(a.film),
         "-frames:v", "1", "-vf", "scale=960:-2", "-q:v", "3", str(poster)])

    url = a.url or f"https://github.com/{REPO}/releases/download/examples/{a.slug}.mp4"
    insert(README, a.skill, entry(a, info, url))

    print(f"video   examples/media/{a.slug}.mp4 (git-ignored)")
    print(f"cover   examples/posters/{a.slug}.jpg")
    print(f"entry   examples/README.md under ## {a.skill}")
    print("next    fill the <!-- fill --> markers, look at the cover, run python3 scripts/check.py")
    if not a.url:
        print(f"upload  gh release upload examples examples/media/{a.slug}.mp4")


if __name__ == "__main__":
    main()
