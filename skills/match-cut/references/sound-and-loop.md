# Sound and the loop

The music sets the clock, the ticks make the speed felt, one hit lands the brand, and a loop needs
its seam built on purpose. The core sound rules (levels, mixing, mastering) are in
`../video-core/SKILL.md`; this page is what a match cut adds.

## Contents

- Pick the take for its shape
- Making a take
- Energy over genre
- The timeline
- Ticks
- The brand's hit
- Mastering a quiet build into one big hit
- A loop

## Pick the take for its shape

Pick by shape first, then let the user listen.

- A loop needs a real gap and then a drop: the film starts on the drop.
- A one-shot film needs one impact with nothing after it.

`onsets.py` decides without ears. After the hit, the next onsets should be far weaker:

```bash
python3 ../video-core/scripts/onsets.py audio/take.wav 7.8 11 4 --low
```

A take that kept drumming after its "final hit" measured 0.76, then 0.82 and 1.00 after it; a
clean one went 1.00, then 0.39. Only the clean one can carry a brand landing.

## Making a take

`../video-core/scripts/music.py` makes takes from a composition plan and checks the plan before it
spends anything: every section at least 3 s (the API refuses shorter ones with HTTP 422). It is a
paid call, so ask first.

By default it sends the plan to `music_v2_5`, which holds the section lengths: a 12.5 s plan came
back 12.51 s long at 120.07 BPM, with its impact at 8.027 s for 8.0 asked, a steady build before it
and a clean decay after. The older `music_v1` made the same plan as three separate hits with
near-silence between them, right under the fastest cuts. Still measure every take with
`beatgrid.py` and `onsets.py`, and put the picture on what you measure.

## Energy over genre

- A hard, fast take (phonk at 130 BPM) carried both worked examples.
- A dark cinematic take (low staccato strings, taiko, a ticking pulse, one orchestral impact) can
  look right for a serious brand on paper, but its quiet build leaves nothing to open on, and this
  film opens at full speed.
- Reusing a take that already worked is fine when its licence allows it.

## The timeline

One `mix.py` timeline holds the whole sound. Paths are relative to the JSON file. For a take whose
drop is at 12.0 s, at 130.01 BPM (one beat is 0.4615 s; beat 12 is 5.538 s, beat 16 is 7.384 s,
beat 20 is 9.230 s):

```json
{
 "duration": 9.2301,
 "T": {"hit": 5.5379, "stop": 7.384},
 "music": [
  {"file": "take.wav", "from": 12.0, "at": 0, "fadeIn": 0.005, "fadeOutAt": 7.384, "fadeOut": 0.01},
  {"file": "take.wav", "from": 10.154, "at": 7.384, "fadeIn": 0.005}
 ],
 "events": [
  {"at": "hit", "kind": "sfx", "file": "impact.wav", "align": "onset", "gain": -4, "dip": true,
   "layers": [{"file": "impactMetal_medium_000.ogg", "gain": -6, "hp": 250}]},
  {"at": "stop", "kind": "sfx", "file": "end-impact.wav", "align": "onset", "gain": -3, "dip": true}
 ]
}
```

- The first bed starts the take at its drop on frame 0 and stops it dead on beat 16.
- The second bed is the loop's lead-in (see A loop). Leave it out of a one-shot film.
- Append the events from `cutgrid.py --events-out ticks.json` to `events`.

```bash
python3 ../video-core/scripts/mix.py film/audio/timeline.json film/audio/mix.wav
python3 ../video-core/scripts/mixcheck.py film/audio/timeline.json
```

## Ticks

A shutter tick on every fast cut, rising in pitch and level as the cuts speed up, is what makes the
speed felt (`beat-clock.md` has the numbers). Ticks at -10 dB were buried under a hard take: the
ramp from -7 to -1 dB is the floor. Check them with `mixcheck.py`; a tick more than 10 dB under the
music in its best octave is buried, so raise the gain or thin the music.

## The brand's hit

- **It needs a top.** A bass-only whomp disappears on a phone speaker, which plays little under
  300 Hz. Use a full impact plus a recorded top as a layer (`layers` above).
  `../video-core/assets/sounds/kenney/` has CC0 impacts.
- **Never stack an impact on the take's own impact.** If the take has its own hit on beat 12, let
  it carry the landing. When a layered impact made `mix.py` warn that its limiter was holding
  8.8 dB at the hit, the layer had to come down to -15 dB. Act on that warning every time.
- **A product's real sound** at its moment (its own start chime, its own shutter), never a stock
  ding.

## Mastering a quiet build into one big hit

This is the hardest shape to master. Brought to -14 LUFS over 12 s, the limiter still held 8 to
9 dB on a score's own hit (6 dB at -16 LUFS). For the final mix, compress the build up (raise the
quiet part) rather than let the limiter flatten the hit. Mux with `master.py --audio`, which keeps
the hit where the timeline put it.

## A loop

A social feed loops a short video anyway, so build the seam on purpose:

- **A whole number of bars.** `cutgrid.py --loop-bars 5`: 277 frames at 130 BPM.
- **The take's own lead-in under the last shot.** Play the 4 beats from just before the take's
  drop as a second bed from beat 16 to the end (the second bed above: `from` is the drop minus 4
  beats). The restart then lands on the drop the way the track does.
- **The seam is one more match cut.** Keep the brand's circle on the end frame (the URL under it),
  so the cut from the last frame back to frame 0 goes circle to circle.
- **Judge the seam on a three-times preview, encoded once.** Repeating an already encoded file
  stream-copies its AAC, and every seam drifts by the encoder's delay. Loop the WAV and the
  picture in one encode:

```bash
ffmpeg -stream_loop 2 -i film/out/picture.mp4 -stream_loop 2 -i film/audio/mix.wav \
  -map 0:v -map 1:a -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 256k film/out/seam-x3.mp4
```

The preview must be exactly three times the film's frames (831 for 277). Check the drop lands on
each restart (`onsets.py film/out/seam-x3.mp4 9.0 9.5 2 --low`, and again around 18.46 s), look at
the frames either side of each seam, then give the preview to the user to listen to.
