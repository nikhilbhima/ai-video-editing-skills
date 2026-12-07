# Building the film

The film is one Python script, `<film>/film.py`, that lists shots in time order and renders them
with `../video-core/scripts/photofilm.py`. The moves of this style (the poster push-in, logo cards,
bursts, pairs, the grid, prints) are ready-made in `scripts/recap.py`. No browser and no Remotion
licence: Python, OpenCV and ffmpeg only.

## Contents

- Setup
- The film script
- The clock
- The moves, one by one
- Anything else: Still and Layered
- Render and check
- Caches and other traps

## Setup

Needs Python 3.10+ with numpy, opencv-python and Pillow, and ffmpeg. Ask the user before
installing (`python3 -m pip install numpy opencv-python Pillow`). The folder:

```
<film>/
  brand/logo.png          the event's logo, transparent background
  brand/symbol.png        the symbol alone, for the grid's centre tile
  work/full/<id>.jpg      from scripts/ingest.py
  work/eyes.txt           from eyes.swift: the faces that whole-room framing uses
  work/clips/pan/0001.jpg the phone pan's frames (reading-the-photos.md, Phone clips)
  work/plates/            photofilm's cache of graded photos
  work/align.json         photofilm's cache of burst alignments
  film.py
  out/
```

## The film script

A short example: an invented student hackathon, 120 BPM, the drop at 4.0 s. Replace the ids
with yours from `work/list.md`, and `SKILL` with the absolute path of this skill's folder.

```python
import os, sys
SKILL = '/absolute/path/to/skills/event-recap'
sys.path.insert(0, os.path.join(SKILL, 'scripts'))
import recap as rc
pf = rc.pf                                          # photofilm, from ../video-core/scripts

FILM = os.path.dirname(os.path.abspath(__file__))
pf.configure(FILM)                                  # 1920 x 1080, 30 fps
clock = rc.Clock(bpm=120.0, drop=4.0)               # from beatgrid.py on the final music file
kf = clock.kf
EIGHTH, SIXTEENTH, BEAT = clock.frames(0.5), clock.frames(0.25), clock.frames(1)

CARD, CARD_BOX = rc.logo_card(os.path.join(FILM, 'brand/logo.png'), width=720)
GROUP = rc.full_frame(112)                          # the group photo, framed on every face
TEAM_TILES = [40, 47, 52, 58, 63, 69, 74, 80, 84, 101, 104, 108, 44, 71]  # 12 teams + 2 crowd photos

shots = []
shots.append(rc.push_into(1, wordmark=(640, 1180, 520, 130), target=CARD_BOX, start=0, end=kf(-2)))
shots.append(rc.card(CARD, kf(-2), kf(0)))
shots.append(pf.room_shot(4, kf(0), kf(2)))         # the drop: the whole hall
shots.append(rc.full(5, kf(2), kf(3)))
shots.append(rc.pair(17, 18, kf(3), kf(5), rc.last_frame(shots, kf(3))))
# ... building, then one photo per team, each pf.room_shot(id, kf(j), kf(j + 1))
shots.append(pf.Video(kf(18), kf(22), os.path.join(FILM, 'work/clips/pan'), 30,
                      keys=[(0.0, 1.0), (0.5, 1.4), (1.4, 5.2), (2.0, 5.6)]))
# ... the last teams
shots.append(rc.grid(TEAM_TILES, os.path.join(FILM, 'brand/symbol.png'),
                     kf(26), kf(31), rc.last_frame(shots, kf(26)), SIXTEENTH))
shots += rc.burst([88, 89, 90, 91], kf(31), EIGHTH)
shots.append(rc.full(86, kf(33), kf(36), push=1.03))  # the prize, whole, 1.5 s
# ... every prize group, two or three reactions between
shots.append(rc.prints([7, 33, 52, 71, 99], GROUP, 31, kf(50), kf(60), BEAT))
shots.append(rc.hold(GROUP, kf(60), kf(64)))
shots.append(rc.card(CARD, kf(64), kf(68)))
END = kf(68)

if __name__ == '__main__':
    if '--stills' in sys.argv:
        pf.stills(shots, range(0, END, 8), os.path.join(FILM, 'out/stills'))
    else:
        pf.render(shots, os.path.join(FILM, 'out/picture.mp4'), END)
```

Shots must be in time order and must not overlap: photofilm draws the first shot whose
`[start, end)` holds the frame, and a frame no shot covers renders black.

## The clock

`rc.Clock(bpm, drop)` counts film time in beats from the drop. `kf(0)` is the drop, `kf(-2)` is
two beats before it, `kf(10.5)` is an eighth note after beat 10. Lay every shot out in beats: when
the music gets two more bars, add 8 to the beats after the insert and nothing else moves out of
sync. Take `bpm` and `drop` from `beatgrid.py` and `onsets.py --low` on the final music file, not
the file you started with.

## The moves, one by one

### The poster push-in: `rc.push_into(pid, wordmark, target, start, end)`

The poster fills the frame on the first frame and its wordmark (x, y, w, h in the poster's
full-size pixels, read off the photo) lands exactly on `target` (the logo's box on the card, which
`rc.logo_card` returns) on the last frame. The scale eases in (accelerates), and the last 6 frames
get motion blur, so the cut to the card reads as one move.

The maths, if you need it elsewhere: a push about a fixed point maps a photo point x to the frame
as `frame = P + s * (x - Q)`, where Q is the photo point that never moves and P is where it sits.
Each framing is `frame = t + s * x`, so the two ends give `t0 = P - s0 * Q` and `t1 = P - s1 * Q`.
Subtract: `Q = (t0 - t1) / (s1 - s0)`, then `P = t0 + s0 * Q`. In photofilm that is
`pf.Still(pid, start, end, a=Q, at=P, s0=s0, s1=s1)`.

### Logo cards: `rc.logo_card(path, width)` and `rc.card(img, start, end)`

The logo centred on black (720 px wide is a good start at 1080p), with no film grain so the black
stays black. The same card opens and closes the film. These are the only frames allowed to be
black or still.

### Whole rooms and single photos: `pf.room_shot(id, start, end)` and `rc.full(id, start, end)`

`pf.room_shot` frames the photo at its full width on every face in `work/eyes.txt`, pushing from
1.0 to 1.06; blurred sides appear only when the faces need more height than 16:9 gives. Pass
`push=(1.0, 1.03)` for a calmer shot. `rc.full` fills the frame around a point (fractions `ax`,
`ay`; default the middle, a little high) and pushes 1.05: use it for the prize, a close moment, a
portrait photo that is better cropped than paired.

### Bursts: `rc.burst(ids, start, step)`

Aligns every photo on the first (`pf.align`: ORB features, a RANSAC similarity, cached in
`work/align.json`), grades them all like the first, and finds the one zoom at which every aligned
photo still fills the frame. `step` is frames per photo: `EIGHTH`. It prints `aligned 89->88
inliers 1397 scale 1.000` per photo. A scale far from 1 (1.24) is a photo taken zoomed in: give
it its own burst after the others (`rc.burst([92, 91], ...)`) so the jump lands on a beat as a
punch-in. `WARN weak alignment` means fewer than about 25 good matches: cut those photos plainly.

### Side-by-side pairs: `rc.pair(i, j, start, end, ground)`

Two halves with an 8 px seam, each crop 5% taller than the frame so it can drift. The left half
slides down from the top, the right up from the bottom 2 frames later, each easing out over 8
frames; then they drift in opposite directions, each by half that extra height, over the shot. `ground` is
`rc.last_frame(shots, start)`, so the halves slide in over the previous shot. Hold a pair 2 beats
or more: two photos need longer than one.

### The phone pan: `pf.Video(start, end, frames_dir, src_fps, keys)`

`keys` are `(seconds from the shot's start, seconds in the clip)`, interpolated through a monotone
cubic (Fritsch-Carlson), so the clip never runs backwards. Slow, fast, slow:
`[(0.0, 1.0), (0.5, 1.4), (1.4, 5.2), (2.0, 5.6)]` spends 0.5 s on the presenter, races 3.8 s of
the pan in 0.9 s, and eases onto the audience. When the clip runs faster than real time, frames are
blended in proportion to the speed, which gives natural motion blur. The clip is graded like a
photo. Frames must already be 1920 x 1080 (see the ffmpeg line in `reading-the-photos.md`).

### The grid: `rc.grid(ids, symbol_path, start, end, ground_from, step)`

`ids` fills `cols x rows - 1` tiles (default 5 x 3, 8 px gaps, so 14 ids); the centre tile is
the symbol, landing last. Tiles pop in one per `SIXTEENTH` in a shuffled order (`seed` changes the
order), each growing from 0.86 to 1.0 over 4 frames while fading in over 3. The dark ground fades
in from `ground_from` over 6 frames. 14 tiles take 1.75 s at 120 BPM: give the grid 5 beats so it
holds a beat after the symbol. Each tile is `pf.box_around` its faces: if a tile shows the wrong
people, crop that photo yourself with `pf.graded_crop(id, box, w, h)` and build the grid by hand.

### Prints and the ending: `rc.prints(ids, last, room_id, start, end, step)` and `rc.hold(img, start, end)`

Each print is 720 x 480 with a 16 px white border and a soft shadow, scattered up to 420 px
sideways and 200 px up or down from the centre, tilted up to 7 degrees, landing one per `step`
(a `BEAT`). `last` is `rc.full_frame(group_id)`: it lands like the others, then opens to fill the
frame with its border off the edges. Follow it with `rc.hold(last, end, ...)`: its first frame is
exactly the prints' last frame, so the cut cannot be seen. Leave the prints shot at least
`len(ids) + 3` beats.

## Anything else: Still and Layered

- `pf.Still(id, start, end, a, at, s0, s1=None, rot=0, ease=pf.smooth, size=pf.fullsize(id), blur=None,
  drift=0, extra=None)` places photo point `a` (full-size pixels) at frame point `at`, scale `s0` to
  `s1` on a log ease. `blur(f)` returns how many sub-frames to blend; `extra(f)` multiplies the
  scale per frame (a punch-in on a hit). Always pass `size`, and run `pf.fit(shot)` when the photo
  must cover the frame.
- `pf.Layered(start, end, background)` draws `background(f)` (a frame-sized image), then each layer
  added with `.add(img, anim, border=0, shadow=0.0)`, where `anim(f)` returns
  `(cx, cy, scale, rotation_degrees, alpha)` or `None` to hide it.
- Set `shot.no_grain = True` on any shot that must stay clean (cards, flat colour).

## Render and check

```
python3 <film>/film.py --stills
python3 ../video-core/scripts/sheet.py <film>/out/stills <film>/out/sheet.jpg 8 240
python3 <film>/film.py
```

- Look at the stills sheet before every full render: framing, a face cut by a tile, a black frame
  between shots, the prize whole. Stills are named by frame number (frame / 30 = seconds).
- The render writes `out/picture.mp4` (H.264, crf 14, no sound). A 35 s film with about 60 shots
  takes about five minutes on an 8 GB laptop. To redo one part, render a range with
  `pf.render(shots, out, end, start=...)` and check it, then render the whole film once.
- Then sound and finish: `music-and-pacing.md`.

## Caches and other traps

- **Plates are cached by photo id**, not by framing. After changing a room crop (`extra_top`, a
  manual `crop`), delete `work/plates/room_<id>.png*`. A shot zoomed in further than before can
  look soft from an old, smaller plate: delete `work/plates/<id>.png*`. `blurfaces.py` deletes a
  photo's plates itself.
- **Bursts are cached by pair** (`work/align.json`, keys like `89->88`). Delete the file if you
  replace photos under the same ids.
- **Gaps render black.** Check `shot.end == next_shot.start` everywhere; `clipqc.py` will flag a
  gap as black frames.
- **The grain** (a fixed set of 6 noise frames) is on every shot except those marked `no_grain`.
