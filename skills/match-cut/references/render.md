# Render

The film is rendered in Python with `../video-core/scripts/photofilm.py`: OpenCV places each
picture per frame and ffmpeg encodes. No browser, no Remotion licence. A 9 s square film of 277
frames renders in under a minute on a recent laptop.

## Contents

- The film folder
- The render script
- Stills first
- The spin
- The brand's pulse
- The end frame
- A push into a feature
- Shakes and glows
- After the render

## The film folder

```
film/
  cuts.json        cutgrid.py --out (with --loop-bars for a loop)
  order.json       picture names in cut order: ["01-plate", "02-clock", ...], at least as many as slots
  aligned/wide/    shapelock.py output, plus brand.jpg (the brand's circle, lined up the same way)
  card.png         the end frame at the film's size
  low.json         the music's low end per frame (below)
  audio/mix.wav    mix.py output, the film's whole sound
  out/
```

`low.json` comes from the finished mix, so its frame numbers match the film's:

```bash
python3 ../video-core/scripts/bands.py film/audio/mix.wav film/low.json
```

With the default 8 bands, band 0 is 90 to 152 Hz, already smoothed like a meter (fast attack,
slower release) and scaled 0 to 1.

## The render script

Save as `film/render.py` and run it with the path of the video-core skill folder and the film
folder:

```bash
uv run --with opencv-python-headless --with numpy python3 film/render.py ../video-core film
```

```python
import json, sys
from pathlib import Path
import cv2, numpy as np

CORE, FILM = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(CORE / "scripts"))
import photofilm as pf

SIZE, FPS = 1080, 30
pf.configure(str(FILM), size=(SIZE, SIZE), fps=FPS)
grid = json.loads((FILM / "cuts.json").read_text())
names = json.loads((FILM / "order.json").read_text())
low = [b[0] for b in json.loads((FILM / "low.json").read_text())["frames"]]
beat = lambda b: round((grid["first_beat"] + b * grid["beat_s"]) * FPS)      # a beat's frame
hit, stop = grid["hit_frame"], beat(grid["hit_beat"] + 4)                    # the brand holds 4 beats
end = grid.get("loop_frames") or beat(grid["hit_beat"] + 8)
ground = np.zeros((SIZE, SIZE, 3), np.uint8)       # BGR; the same colour as shapelock.py --ground
c = SIZE / 2

def spin(f, w0=25.0, w1=300.0):
    """One wheel for every picture: degrees turned by frame f, speeding up from w0 to w1 deg/s at the hit."""
    T, t = hit / FPS, min(f, hit) / FPS
    return w0 * t + (w1 - w0) * t ** 3 / (3 * T * T)

def shot(name, start, until, anim):
    s = pf.Layered(start, until, lambda f: ground)
    s.add(cv2.imread(str(FILM / "aligned" / "wide" / f"{name}.jpg")), anim)
    return s

shots = [shot(names[s["i"]], s["from"], s["from"] + s["dur"], lambda f: (c, c, 1.0, spin(f), 1.0))
         for s in grid["slots"]]
shots.append(shot("brand", hit, stop, lambda f: (c, c, 1 + 0.04 * low[min(f, len(low) - 1)], 0.0, 1.0)))
card = cv2.imread(str(FILM / "card.png"))
shots.append(pf.Layered(stop, end, lambda f: card))

if "--stills" in sys.argv:
    sl = grid["slots"]
    pf.stills(shots, [0, sl[len(sl) // 2]["from"], sl[-1]["from"], hit + 5, stop + 5],
              str(FILM / "out" / "stills"), film_grain=False)
else:
    pf.render(shots, str(FILM / "out" / "picture.mp4"), end, film_grain=False)
```

`pf.Layered(start, end, background)` draws a background and then each layer placed per frame by
`anim(f) -> (centre x, centre y, scale, rotation in degrees, opacity)`. Frames run from `start` to
`end - 1`, so the render of `end` frames finishes on the last planned frame and a loop never shows
frame 0 twice.

## Stills first

Run with `--stills` and show the user the five stills (the first frame, mid-run, the flicker, the
brand, the end frame) before the full render. The first still is the thumbnail.

## The spin

All pictures turn together, faster and faster to the hit, and the angle carries across every cut,
because `spin(f)` depends only on the frame, not on the picture. Ranges that worked: 25 to 300
degrees a second for photos that keep their own worlds, a calmer 12 to 160 for cut-outs on one
ground. The wide copies (1536 px) never show a corner at any angle. The brand's circle lands
upright and does not turn.

## The brand's pulse

The brand's circle scales with the music's low end: `1 + 0.04 * low`. Keep the depth small (a few
per cent) so the brand's circle still reads as the same size as every circle before it.

## The end frame

One PNG at the film's size, on the ground colour: the brand's circle at the same place and size
as `brand.jpg`, the URL under it, nothing else. Start from `film/aligned/brand.jpg` and draw the URL
with Pillow (`ImageDraw.text` with the brand's font file), or screenshot an HTML card with the
headless-browser command in `lining-up.md`. Keeping the circle makes the seam back to frame 0 one
more matched cut (`sound-and-loop.md`). For a film that does not loop, the URL alone is enough.

## A push into a feature

With the push copy from `lining-up.md` (lined up at 2.7 times the size), replace that picture's
shot, after the `shots` list is built:

```python
i = names.index("eye")                                   # the pushed picture's slot
a, b = shots[i].start, shots[i].end
push = cv2.imread(str(FILM / "aligned" / "push" / "eye.jpg"))

def zoom(f, k=2.7):
    u = min(max((f - a) / max(1, b - 1 - a), 0), 1)
    return (c, c, k ** (pf.ease_in(u) - 1), spin(f), 1.0)   # 1/k at the start, 1.0 at the end

shots[i] = pf.Layered(a, b, lambda f: ground).add(push, zoom)
```

The scale runs on a log scale with an ease-in, so the push gathers speed into the next cut. On its
first frame the iris sits at the run's radius, like every other picture. Give a push a slot of a
beat or more (a `hold` or `1:` section): over 3 frames it does not read.

## Shakes and glows

- **Shake by degrees, with a small scale-up.** A rotation in the wrong unit (0.1 meant as degrees
  but read as radians) turns into about 6 degrees and shows the frame's edge. A frame-size picture
  turned by angle a needs a scale of at least cos(a) + sin(a) to hide its corners: 1.7 per cent more
  for 1 degree, 3.5 for 2.
- **A glow belongs on the shape itself**: blur a copy of its own mask and add it under the shape. A
  separate radial gradient behind a shape that changes leaves a ghost ring.

## After the render

```bash
python3 ../video-core/scripts/master.py film/out/picture.mp4 film/out/film-master.mp4 --audio film/audio/mix.wav
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 film/out/film-master.mp4
python3 ../video-core/scripts/filmsheet.py film/out/film-master.mp4 film/out/check.jpg --fps 3
python3 ../video-core/scripts/motionqa.py film/out/film-master.mp4 --loop --holds 7.38-9.23
python3 ../video-core/scripts/deliver.py film/out/film-master.mp4 film/out/deliver --name match-cut
```

- The frame count must equal the plan (277 for the default loop). Mux with `master.py --audio`, not
  a hand `ffmpeg -shortest`: the AAC encoder's priming makes the sound look shorter, and
  `-shortest` cut the last 3 frames of an end card.
- `filmsheet.py`: the brand and the end frame hold 1.5 s or more, and no black frames sit between
  cuts.
- `motionqa.py --loop` reports the seam from the last frame into the first as a jump: on a match
  cut that is expected. Check on the stills that the circle sits at the same place on both sides.
