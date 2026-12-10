---
name: match-cut
description: Use when someone wants a match cut film, one shape through many worlds. A circle (a wheel, a clock, the moon, an eye) stays at the same spot and size through dozens of different pictures, cut on the music's beat and speeding up, ending on a brand mark. Makes a 9 s square loop from public-domain museum photos. Not for morphs between AI shots, a product animation (product-film) or a photo recap (event-recap).
license: MIT
compatibility: Needs the video-core skill, ffmpeg and Python 3.10+ with numpy; OpenCV and Pillow run through uv. The cut-out mode needs macOS 14+ with the Swift toolchain. Renders in Python, so no Remotion licence is needed.
metadata:
  kind: style
  engine: python
  status: "ready"
  preview: "https://github.com/nikhilbhima/ai-video-editing-skills/releases/download/examples/match-cut-circles.mp4"
  example: "https://github.com/nikhilbhima/ai-video-editing-skills/blob/main/examples/README.md#match-cut"
  learned-from: "original"
  author: "nikhilbhima"
---

# Match cut

A fast run of 40 or so different pictures that keeps one shape fixed: every circle at the frame's
centre at one radius, cut on the beat and getting faster, so the shape stays and the world around
it changes. The brand lands as the last circle. It is best as a short square loop for a social
feed, built from public-domain photos. It is not a morph (no shape turns into another), not a
product walkthrough, and not a story told in words: the order of the pictures carries the story.

## Before you start

Read `../video-core/SKILL.md` first. It holds the rules every style follows (ask before installing
or spending, true facts only, check every cut, never post for the user), the plan, the sound and
the finish. If `video-core` is not installed next to this skill, stop and tell the user to run:

```
npx skills add nikhilbhima/ai-video-editing-skills --skill video-core
```

This style renders in Python with `../video-core/scripts/photofilm.py` (OpenCV and ffmpeg, no
browser), so it needs no Remotion licence. Script paths below are relative to this skill's folder.

## What you need from the user

- **The family and its order.** What runs through the film and why it runs in that order (cold to
  warm, oldest to newest, small to large). If they say "you decide", pitch 2 to 3 families, each
  with its first picture, its last picture and its order, and wait for a pick.
- **The brand's circle.** A round logo mark (an SVG is best), or a round element of the product (a
  button, a dial, a loading ring). If the mark is not round, say so before anything else: the cut
  only works when the last shape matches.
- **The end frame.** Default: the brand's circle with the URL under it, held at least 1.5 s, so
  the loop's seam is one more matched cut. No version number, no slogan.
- **The music.** A take they own or have licensed, or one made with `../video-core/scripts/music.py`
  (paid: ask first). Default: a hard, fast take with a clear drop, 120 to 130 BPM.
- **Size and length.** Default: 1080 x 1080, 5 bars (9.2 s at 130 BPM), made to loop.

## The shape

The default film at 130 BPM and 30 fps, 43 pictures (`cutgrid.py --bpm 130.01 --loop-bars 5`):

| Beats | Seconds | Frames | What is on screen |
|---|---|---|---|
| 0 to 4 | 0 to 1.85 | 0 to 55 | Eighths from the drop on frame 0: 8 pictures, 6 to 7 frames each |
| 4 to 11 | 1.85 to 5.08 | 55 to 152 | Sixteenths: 28 pictures, 3 to 4 frames each |
| 11 to 12 | 5.08 to 5.53 | 152 to 166 | Flicker: 7 pictures, 2 frames each |
| 12 to 16 | 5.53 to 7.38 | 166 to 222 | The brand's circle, one more matched cut, pulsing to the music's low end |
| 16 to 20 | 7.38 to 9.23 | 222 to 277 | The music stops dead on one end impact; hard cut to the end frame (circle and URL) |

- Frame 1 is already the run, and it is the thumbnail. No intro, no title.
- No text on the pictures. A year under every picture makes the eye read instead of watch and
  slows the run. The post's caption can carry the story ("5,500 years of the wheel").
- Every picture turns with one shared spin that speeds up to the hit, carried across every cut.
- Under 2 frames a picture does not register.

Two worked examples run on this clock (numbers in `references/beat-clock.md`):

- **Circles through history, ending on a brand mark.** 43 public-domain circles (a plate, a clock,
  a planet, an eclipse, an iris) running cold to warm and ending on the Sun, so an orange round
  mark reads as the next warm thing. Photos keep their own worlds around the circle.
- **The wheel from 3500 BC to today.** 43 wheels in date order, each cut out onto one black ground,
  ending on a bike brand's round mark. No dates on screen.

## Steps

1. **Pitch and plan.** Follow the flow in `../video-core/SKILL.md`: pitch 2 to 3 families, list every
   tool and cost, and wait for a yes. Write the order down before searching.
2. **Measure the music.** `../video-core/scripts/beatgrid.py` for the BPM and first beat,
   `onsets.py` and `shape.py` for the drop and the end hit. Start the take at its drop, or pass the
   drop's time as `--first-beat`. See `references/sound-and-loop.md` for picking a take.
3. **Lay the clock.** `scripts/cutgrid.py --bpm <bpm> --first-beat <s> --loop-bars 5 --out film/cuts.json`.
   It prints how many pictures the run needs. See `references/beat-clock.md`.
4. **Find about 1.5 times that many pictures.** `../video-core/scripts/museum.py search`, then `sheet`
   to pick by eye, then `fetch` only the picks. Log every licence. See `references/finding-pictures.md`.
5. **Line them up.** `scripts/shapelock.py items.json film/aligned/` (through uv, for OpenCV). Show
   the user `film/aligned/_sheet.jpg`: every ring should sit on the red ring. Drop or fix the misses,
   then write `film/order.json`, the picture names in cut order. See `references/lining-up.md`.
6. **Make the brand's circle.** Render the logo to a transparent PNG and line it up like any
   picture, as `brand`. Make the end frame as one PNG at the film's size: the same circle at the
   same place, the URL under it.
7. **Build the sound.** Ticks from `cutgrid.py --ticks`, the music beds, the brand's hit and the end
   impact in one `mix.py` timeline; check it with `mixcheck.py`. See `references/sound-and-loop.md`.
8. **Render.** The photofilm script in `references/render.md`. Render 5 stills first (the first
   frame, mid-run, the flicker, the brand, the end frame) and show them before the full render.
9. **Master and check.** `master.py film/out/picture.mp4 film/out/film-master.mp4 --audio
   film/audio/mix.wav`, then every check below, then `deliver.py`.
10. **Show the user the film** and wait for their yes. Never post it for them.

## Keep and change

- **Keep:** one centre and one radius (30% of the width) for every picture; fast from frame 1, then
  faster, then the hit; every cut on the beat grid; the brand as one more matched cut on a section
  change; no text on the pictures; one shared spin; ticks that rise with the cut rate.
- **Change:** the family and its order, the ground colour, the music and its tempo (re-run
  `cutgrid.py`), the frame size (the radius follows at 30% of the width), the end frame.

## Checks

On top of the core finish checks in `../video-core/SKILL.md`:

- Every ring on `_sheet.jpg` sits on the red ring, and the brand's circle matches it.
- `cutgrid.py` printed no 1-frame warning.
- The brand lands on a section change of the music (beat 12, exactly 3 bars after the drop), never
  in the middle of a bar.
- The delivered file has exactly the planned frames: `ffprobe -v error -count_frames -select_streams
  v:0 -show_entries stream=nb_read_frames -of csv=p=0 film-master.mp4` prints 277 for the default.
- `filmsheet.py` on the result: the brand's circle and the end frame each hold at least 1.5 s, and
  there are no black frames between cuts.
- `mixcheck.py`: no tick and no hit is buried (more than 10 dB under the music), and every limiter
  warning from `mix.py` has been acted on.
- For a loop: the seam judged on a three-times preview (`references/sound-and-loop.md`).
- `licenses.md` lists every picture's source, licence and page.

## Known limits

- `shapelock.py` only finds circles. Another shape (a square, a horizon, an eye's outline) needs a
  `manual` hint for every picture.
- Circle detection throws most photos out: expect to keep about 1 in 30 from a broad search.
- A photo whose circle fills its frame on a busy background fails as "overflow" rather than show a
  smeared edge. Use the cut-out mode, or find a wider photo.
- The cut-out mode uses Apple Vision, so it needs macOS 14+. On other systems use the photo modes.
- The Art Institute of Chicago blocks scripted access, so `museum.py` does not search it.

## Other match cuts

This skill makes circle runs from photos. For the kinds below, Supercut (github.com/0xpratzyy/supercut,
MIT, a Claude Code skill, not yet tested here) has the tools; keep this skill's plan, checks and
sound around it.

- **A face across years.** About 35 to 45 talking-head clips of one person, eyes tracked on every
  frame and pinned to one spot and size. Its timing, in frames: a held opener, then cuts of 6, 5, 4,
  then 2 to 3 frames; a two-shot breath about 65% of the way in; a held last face that shrinks into a
  thumbnail; no push-in on shots under 6 frames.
- **A word on real signs or headlines.** The same word found on street signs (Apple Vision text
  recognition on Wikimedia Commons photos) or each word of a sentence on a different real web page,
  locked to one centre, baseline and cap height within 2 px.
- **Circles in moving clips.** The same circle lock, tracked frame by frame through video.
- **Motion match cuts.** The moving subject of each shot (a runner, a car) lands where the last one
  was, at the same size and speed.
- It also writes a Premiere or Resolve timeline of every cut, for an editor who wants to finish by
  hand.

Its rule matches ours: a picture the lock can't find is dropped, never shown off-centre.

## Learn more

- `references/finding-pictures.md`: choosing the family and its order, searching open collections,
  how many to fetch, dates and licences.
- `references/lining-up.md`: `shapelock.py` modes and fields, cut-outs, wide copies for the spin,
  pushes into a feature, the logo from an SVG.
- `references/beat-clock.md`: `cutgrid.py` plans, the fast clock, the brand's landing, the two
  worked examples, ticks.
- `references/render.md`: the photofilm render script, the spin, the pulse, the end frame, shakes.
- `references/sound-and-loop.md`: picking the take, ticks, hits, mastering a big impact, the loop.
- `../video-core/SKILL.md`: the rules, the flow, sound and finish shared by every style.
