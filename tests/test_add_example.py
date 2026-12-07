#!/usr/bin/env python3
"""Checks for scripts/add_example.py: it measures a small clip, writes an entry with its facts and
fill markers, and puts the entry at the end of the right skill's section (or a new section before
the last one). Works on a copy; the real examples/README.md is never touched.

  python3 tests/test_add_example.py        (from the repo root)
"""
import importlib.util
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("add_example", HERE.parent / "scripts" / "add_example.py")
ax = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ax)
ok = True


def check(name, cond, detail):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name + ": " + detail)


class Args:
    skill, slug, title, look, alt = "product-film", "demo", "Demo", None, "Demo film"


with tempfile.TemporaryDirectory() as tmp:
    clip = os.path.join(tmp, "clip.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=60:d=2",
                    "-f", "lavfi", "-i", "sine=f=440:d=2", "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", clip], check=True)
    info = ax.measure(clip)
    check("length", abs(info["duration"] - 2.0) < 0.1, f"{info['duration']:.2f} s")
    check("size and rate", (info["width"], info["height"], info["fps"]) == (320, 180, 60.0),
          f"{info['width']}x{info['height']} at {info['fps']}")
    check("loudness", info["lufs"] is not None, f"{info['lufs']} LUFS")

    block = ax.entry(Args, info, "https://example.com/demo.mp4")
    check("fill markers", block.count("<!-- fill") == 3, "three parts left for the maker")
    check("facts", "2 s, 320 x 180, 60 fps" in block, block.split("\n")[6])

    readme = Path(tmp) / "README.md"
    readme.write_text("# Examples\n\n## product-film\n\n### Old\n\ntext\n\n## match-cut\n\n### C\n\n"
                      "## More styles, skills coming\n\n### W\n")
    ax.insert(readme, "product-film", block)
    t = readme.read_text()
    check("into its section", t.index("### Old") < t.index("### Demo") < t.index("## match-cut"),
          "after the last entry of product-film")
    ax.insert(readme, "talk-clips", block.replace("### Demo", "### Clip"))
    t = readme.read_text()
    check("new section", t.index("## talk-clips") < t.index("## More styles"), "added before the last section")

sys.exit(0 if ok else 1)
