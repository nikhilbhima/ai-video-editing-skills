#!/usr/bin/env python3
"""Checks for the match-cut skill's cutgrid.py, against the two worked examples in
skills/match-cut/references/beat-clock.md. Run it after changing cutgrid.py:

  python3 -I tests/test_cutgrid.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "skills", "match-cut", "scripts"))
import cutgrid  # noqa: E402

ok = True


def check(name, cond, detail):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name + ": " + detail)


# circles through history: 130.01 BPM, the drop on frame 0; eighths, sixteenths, then two-frame flicker
g = cutgrid.plan(130.01, 0, 30, "2:4,4:7,flicker:1")
s = g["slots"]
check("circles count", len(s) == 43, f"{len(s)} pictures")
check("circles hit", g["hit_frame"] == 166, f"hit frame {g['hit_frame']}")
check("circles eighths", [x["dur"] for x in s[:4]] == [7, 7, 7, 7], str([x["dur"] for x in s[:4]]))
check("circles flicker", all(x["dur"] == 2 for x in s if x["section"] == "flicker"), "two frames each")
check("circles no gaps", all(a["from"] + a["dur"] == b["from"] for a, b in zip(s, s[1:])),
      "every cut starts where the last ends")
check("default plan", cutgrid.plan(130.01, 0)["hit_frame"] == 166, "the default is the fast clock")

# the wheel from 3500 BC, first (slower) clock: 119.95 BPM, first beat 0.026 s, 43 pictures,
# a 2-beat hold, then the last 14 shared over two beats by "fit"
g = cutgrid.plan(60 / 0.5002, 0.026, 30, "hold:2,1:4,2:4,4:4,fit:2", images=43, zero=True)
s = g["slots"]
check("wheel count", len(s) == 43, f"{len(s)} pictures")
check("wheel start", s[0]["from"] == 0 and s[0]["dur"] == 31, f"first {s[0]['from']}+{s[0]['dur']}")
check("wheel hit", g["hit_frame"] == 241, f"hit frame {g['hit_frame']} (8.03 s)")
check("wheel fit", s[-1]["from"] + s[-1]["dur"] == 241 and min(x["dur"] for x in s) >= 2,
      "ends on the hit, nothing under 2 frames")

ev = cutgrid.ticks(g, "tick.wav")
check("ticks", len(ev) == 30 and ev[0]["rate"] == 0.85 and ev[-1]["rate"] == 2.0,
      f"{len(ev)} ticks, rate {ev[0]['rate']} -> {ev[-1]['rate']}")

try:
    cutgrid.plan(120, 0, 30, "fit:2")
    check("fit without images", False, "should refuse")
except ValueError:
    check("fit without images", True, "refused")

sys.exit(0 if ok else 1)
