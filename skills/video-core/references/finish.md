# Finish: checking every cut, then delivering

Nothing goes to the user until it passes these checks. Look at every image you make; don't just
generate them. `CORE` is the video-core folder (`workflow.md`).

## Contents

- While building
- The whole cut
- The motion check
- The numbers check
- Audio checks
- Phone-size check
- A film with a camera
- Delivering
- Keeping every cut
- Showing the cut

## While building

After each scene: stills at its key moments, a contact sheet, and a look for overlapping text, text
off the frame, black-on-black text, wrong colours, empty frames, and anything that doesn't match the
product's real UI. Stills come from the engine (`engines.md`) or from any render:

```bash
ffmpeg -v error -ss 7.8 -i out/film.mp4 -frames:v 1 out/stills/t0007.80.jpg
python3 $CORE/scripts/sheet.py out/stills out/sheet.jpg 4
```

## The whole cut

```bash
python3 $CORE/scripts/filmsheet.py out/film-master.mp4 out/check-2fps.jpg --fps 2
python3 $CORE/scripts/filmsheet.py out/film-master.mp4 out/check-cut1.jpg --fps 10 --from 7 --to 9.5
```

Read the 2 fps sheet of the delivered file, not the source:

- Every text and payoff holds at least 1.5 s (3 tiles at 2 fps) after it has landed.
- No black or empty tile between beats, unless it is a planned silence under half a second.
- Nothing half-drawn: every transition at 10 fps shows motion, not a jump or a blank.
- The first frame works as a thumbnail (X shows it before play): text or a strong image.
- The end card holds 2 s or more.
- Every fact on screen matches DIRECTION.md's sources.
- Where films break, look at full size: the first frame, the last frame, both sides of every join,
  the fastest motion, and anything small that has to be read (make-the-film's list).

## The motion check

A sheet of stills passes a frozen film, so measure the motion:

```bash
python3 $CORE/scripts/motionqa.py out/film-master.mp4 --holds 12.5-14,40-44 --moves 3.0,6.2,9.8
python3 $CORE/scripts/motionqa.py out/loop.mp4 --loop      # a loop: frames 0 to N-1, the seam flows
```

`--holds` are the planned still windows (text holds, the end card) and `--moves` the times in the
clock where something must move. Any other still stretch of half a second or more, and any move that
shows nothing, is a bug until the plan says otherwise (`directing.md`, Stills lie).

## The numbers check

```bash
python3 $CORE/scripts/clipqc.py out/film-master.mp4
python3 $CORE/scripts/clipqc.py out/final.mp4 --region 0.2,0.1,0.6,0.35 --hold-from 51.35
```

One line per check, each `ok` or `LOOK`: file specs, loudness, frozen picture, black frames, flash
cuts, single odd frames, dead air and clipped samples. For footage under graphics, pass `--region`
for the part that must keep moving (a speaker's face), or run it on the plate itself: graphics keep
moving over a frozen plate and hide it.

## Audio checks

- Loudness of the delivered file: about -14 LUFS integrated, true peak under -1.5 dBTP (`master.py`
  prints it; re-read it on the X file).
- The planned hits land within one frame: `onsets.py --low --rise` on the master around each hit
  (plain `onsets.py` can rank a key click or hi-hat above the drop).
- No clicks at re-cut joins (`recut.py` reports the step at each join).
- Voices sit clearly above the music (ducked about 10 dB).
- `mixcheck.py` shows no buried moment and no limiter hold over 4 dB (`sound.md`).

## Phone-size check

X shows a 1920-wide film at about a fifth of its size in the feed. Scale a few stills to 400 px wide
and read them. At 1080p, small labels need about 48 px or more and titles 96 px or more; 30 px mono
labels are unreadable on a phone. One vertical master for every platform: 1080 x 1920 with every
word inside the middle 1080 x 1350, so a 4:5 crop for the X or Instagram feed still reads.

## A film with a camera

A 3D or filmed-screen film gets four more looks: the hero inside the frame across every fast move
(10 fps strips over each leap, fall and landing), nothing poking through the floor before its reveal,
no blown-out lights in a dark scene, and every word in the world read at 400 px wide while in focus.

## Delivering

```bash
python3 $CORE/scripts/deliver.py out/film-master.mp4 out/deliver --name my-film
```

It writes:

- the X file: H.264 High, crf 15, AAC 256k at 48 kHz, a keyframe every 2 s, `+faststart`;
- a site loop: 1600 wide, crf about 26, plus a muted copy for autoplay;
- a poster from an early frame with the hook on screen (`--poster-at` seconds; default 1.5).

Remotion renders full range (`yuvj420p`), and `master.py` copies the picture untouched, so the master
is still full range. `deliver.py` converts both video files to TV range and tags them BT.709
(`tests/test_deliver.py` in this repo checks it). Check the line it prints, `X file colour range: tv`.
If you encode a file yourself, convert it the same way, or blacks and colours shift after X
re-encodes it (`-pix_fmt yuv420p` alone converts nothing and keeps the full-range tag):

```bash
ffmpeg -i film-master.mp4 -c:v libx264 -preset slow -crf 15 -profile:v high \
  -vf "scale=out_range=tv:in_range=pc" -pix_fmt yuv420p -color_range tv -g 60 \
  -c:a aac -b:a 256k -ar 48000 -movflags +faststart film-x.mp4
```

When sound or the music will be made later, or by someone else, hand over a cue sheet with the film:
one line per event from `timeline.json` (seconds, frame, what happens: cut, wipe, word lands, count
lands, end), so each sound can sit on its frame without re-watching the cut. The promo-teaser skill
(designeraashish/skills, MIT) writes one as `<film>.cues.json` beside every render.

For X, also consider a drop-first cut that starts one frame before the big moment: X autoplays muted
in the feed, and a film whose first second is a black frame with a dot loses people. Offer it as a
second file; let the user choose.

## Single clips for a swipe post

A film made of cards can also post as a swipe post (a carousel of single clips). Build the film so
each card works alone, then cut each card from the master: start on its first frame, stop before
its hand-over to the next card (the last 0.4 s, where text leaves and footage closes), but keep
everything up to a hard cut such as a drop or a hit. Fade the audio in over 0.06 s and out over the
last 0.25 s, and encode each clip like the X file above. Check the post's size first: brand swipe
posts on X mostly use 4:5 (1080x1350), so build in that size from the start if it will be one. On X,
turning sound on for one clip in a swipe post turns it on for all of them, so every clip needs a
clean start and end with sound.

## Keeping every cut

Commit each cut in the film's own git ("cut 3: tighter intro, slice back"), so any earlier cut can be
rebuilt. If the user wants a shareable home for the cuts, suggest a private repo with each cut as a
release (the video and a poster) and a README with the brief, the notes on each cut, every tool and
the exact commands. Push only on the user's go; invite others only if the user says so.

## Showing the cut

Give the user the file path (and open it if you can), the length, and two or three lines on what
changed since the last cut. Name one file as the pick. Don't describe how it "feels". Wait for their
notes (`notes.md`).
