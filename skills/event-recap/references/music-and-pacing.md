# Music and pacing

The music sets every cut, so pick it before the shot list is final, and lay the picture on its
beat grid. Sound rules shared by every style (sourcing, licences, the mix, the master) are in
`../video-core/SKILL.md`; this page is what an event recap needs on top.

## Contents

- Pick a take for its shape
- Making takes
- The beat grid
- Lengthen by whole bars
- Pacing
- Effects
- The mix, written from the picture
- Delivery

## Pick a take for its shape

The shape matters more than the style or the sections a take claims to have:

- **A quiet intro** under the poster and the logo (about 4 s).
- **A big drop** on the first photo: 20 to 35 dB louder than the intro.
- **Steady energy** through the middle, so any shot can sit anywhere.
- **One final hit**, a chord that rings out under the logo card.

A take whose build runs 15 s is useless for a 35 s film, however good it sounds. A take that
ignores the planned sections but has this shape works. Measure without ears first, then let the
user listen:

```
python3 ../video-core/scripts/shape.py take-a.mp3 take-b.mp3 take-c.mp3
python3 ../video-core/scripts/onsets.py take-b.mp3 2 7 3 --low --rise
```

`shape.py` prints loudness per half second and where the drops are; `onsets.py --low --rise`
finds the drop's exact hit.

**For a room of colleagues or a community**, the feel-good take wins: live drums, handclaps, a
bright guitar riff. Brass funk and trap-pop read wrong in that room. Keep two alternates as files
so the user can swap without a new round.

## Making takes

Use a track the user has the rights to, or generate takes with `../video-core/scripts/music.py`
(a paid service: say the cost and ask first). A plan with the shape above, for one take:

```json
{"name": "recap-a",
 "positive_global_styles": ["feel-good indie pop", "live drums", "handclaps", "bright electric guitar riff", "120 BPM", "instrumental"],
 "negative_global_styles": ["vocals", "brass", "trap", "long build"],
 "sections": [
  {"section_name": "Intro", "duration_ms": 4000, "positive_local_styles": ["soft muted guitar", "no drums"], "negative_local_styles": ["drums"], "lines": []},
  {"section_name": "Drop", "duration_ms": 28000, "positive_local_styles": ["the full band enters at once", "steady energy"], "negative_local_styles": ["breakdown"], "lines": []},
  {"section_name": "Final hit", "duration_ms": 6000, "positive_local_styles": ["one final hit", "a chord that rings out"], "negative_local_styles": ["drums after the hit"], "lines": []}]}
```

Section lengths are not always honoured: measure every take (`shape.py`, `beatgrid.py`,
`onsets.py`) and put the picture on what you measure, never on what you asked for.

## The beat grid

```
python3 ../video-core/scripts/beatgrid.py music.wav
```

It prints the BPM, the first downbeat and the bar length ("bar n starts at 0.249 + n * 2.0001").
Feed the BPM and the drop's time to `rc.Clock(bpm, drop)` in `film.py`. Check that the drop sits on
a downbeat; if `onsets.py` puts the hit a few ms off the grid, use the hit's time.

## Lengthen by whole bars

When the film needs more time (more teams than beats, a longer awards section), repeat whole bars
from the steady middle, never the intro, the drop bar or the final hit. Cut a few ms before each
downbeat and join with an 8 ms crossfade, using `../video-core/scripts/recut.py`. To add one bar
(2 s at 120 BPM) by playing bar 6 twice, with bar n starting at 0.249 + 2.0 n:

```json
{"crossfade": 0.008,
 "pieces": [{"at": 0, "from": 0.0, "to": 14.244},
            {"from": 12.244, "to": 14.244},
            {"from": 14.244, "to": 40.0}]}
```

```
python3 ../video-core/scripts/recut.py take-b.mp3 pieces.json music.wav
```

`recut.py` prints where every piece landed and flags a join that may click. Then add 4 beats to
every shot after the insert in `film.py`; nothing before it moves. Run `beatgrid.py` on the new
file to confirm the grid held.

## Pacing

| What | Rhythm at 120 BPM |
|---|---|
| A full-frame photo | 1 beat (0.5 s); 2 for a wide room or a photo that needs reading |
| One team's pitch | 1 beat each, in presenting order |
| A side-by-side pair | 2 beats or more |
| A burst | one photo per eighth note (0.25 s) |
| The prize, whole | 3 beats (1.5 s) |
| Grid tiles | one per sixteenth (0.125 s), then a beat of hold |
| Prints | one per beat, then 2 or 3 beats for the group photo to open |
| The logo cards | 2 beats at the start, 4 or more at the end |

- About 60 shots in 35 s; the average shot is a beat or a little more.
- The drop lands on the first photo: the cut is on `kf(0)`, the frame of the hit.
- Every cut falls on a beat or a subdivision of one. A cut between beats reads as a mistake.
- A slower track (100 BPM, a 0.6 s beat) keeps the same counts in beats; a faster one
  (130 BPM and up) makes one photo per beat feel rushed: use two.

## Effects

| Moment | Sound | Where it comes from | Place it |
|---|---|---|---|
| Poster to logo cut | `whoosh_short.wav` | `sfxgen.py` kit | `"align": "peak"` on the cut |
| Into the drop | `reverse_swell.wav` | `sfxgen.py` kit | `"align": "peak"` (its end) on the drop |
| A zoom-through or punch-in | `whoosh_short.wav` | `sfxgen.py` kit | peak on the cut |
| Each burst photo | a camera-shutter tick: `click_001.ogg` | `../video-core/assets/sounds/kenney/` (CC0) | `"align": "onset"` |
| Each grid tile | a soft tick: `tick_001.ogg` | Kenney (CC0) | onset |
| Each print landing | a light thud: `impactGeneric_light_001.ogg` | Kenney (CC0) | onset |
| The awards to the end | applause | the event's own phone clip; else a CC0 recording, with the user's yes | from the first prize, fading out under the last card |

```
python3 ../video-core/scripts/sfxgen.py <film>/audio/sfx --only whoosh_short,reverse_swell,tick
```

Soft ticks under a full band get buried: in one mix, grid ticks at -13 dB measured buried and
needed 8 dB more. Start them near -5 dB and let `mixcheck.py` decide. Keep the applause well under
the music (around -16 dB) until the last card, where it carries the end so the card is never in
dead silence.

## The mix, written from the picture

`recap.py` puts `.hits` on the shots it makes: the cut out of the poster push, each burst photo,
each grid tile, each print touching down. Write the timeline from them in `film.py`, so sound and
picture come from the same numbers:

```python
import json
push = rc.push_into(...); shots.append(push)        # keep a name for each shot you want sound on
awards = rc.burst([88, 89, 90, 91], kf(31), EIGHTH); shots += awards
everyone = rc.grid(...); shots.append(everyone)
table = rc.prints(...); shots.append(table)

def sfx(frame, file, align, gain, **kw):
    return dict(at=round(frame / pf.FPS, 3), kind='sfx', file=file, align=align, gain=gain, **kw)

events = [sfx(push.hits[0], 'sfx/whoosh_short.wav', 'peak', -8),
          sfx(kf(0), 'sfx/reverse_swell.wav', 'peak', -8)]
events += [sfx(st.hits[0], 'sfx/click_001.ogg', 'onset', -6) for st in awards]
events += [sfx(f, 'sfx/tick_001.ogg', 'onset', -5) for f in everyone.hits]
events += [sfx(f, 'sfx/impactGeneric_light_001.ogg', 'onset', -8) for f in table.hits]
events.append(sfx(kf(31), 'applause.wav', 'start', -16, fadeOut=2.0))
timeline = {"duration": round(END / pf.FPS, 3),
            "music": {"file": "music.wav", "from": 0, "at": 0, "fadeIn": 0.01,
                      "fadeOutAt": round(END / pf.FPS - 1.5, 3), "fadeOut": 1.5},
            "events": events,
            "loudness": {"I": -14, "TP": -1.5, "LRA": 11}}
json.dump(timeline, open(os.path.join(FILM, 'audio/timeline.json'), 'w'), indent=1)
```

Paths in the timeline are relative to the JSON file, so the sounds live in `<film>/audio/`. Then:

```
python3 ../video-core/scripts/mix.py <film>/audio/timeline.json <film>/out/mix.wav
python3 ../video-core/scripts/mixcheck.py <film>/audio/timeline.json
python3 ../video-core/scripts/master.py <film>/out/picture.mp4 <film>/out/film-master.mp4 --audio <film>/out/mix.wav
python3 ../video-core/scripts/onsets.py <film>/out/film-master.mp4 3.5 4.5 2 --low
```

The last line checks that the drop's hit lands on the drop's frame in the finished file.

## Delivery

- **For posting:** `python3 ../video-core/scripts/deliver.py <film>/out/film-master.mp4 <film>/out/deliver --name recap`.
- **For a meeting-room laptop or a big screen:** H.264 at crf 18 with `-tune grain`, so the film
  grain survives instead of turning to blocks, and the BT.709 colour tags written into the stream
  itself with `h264_metadata`. The plain `-colorspace` flags alone can be dropped in a remux, and a
  player then guesses the colours. photofilm's own render leaves some of these tags empty.

```
ffmpeg -i film-master.mp4 -c:v libx264 -preset slow -crf 18 -tune grain -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 \
  -c:a copy -movflags +faststart recap-meeting.mp4
```

Check with `ffprobe -show_streams recap-meeting.mp4`: `color_primaries`, `color_transfer` and
`color_space` should all read `bt709`. Hand the files over; the user shows or posts them.
