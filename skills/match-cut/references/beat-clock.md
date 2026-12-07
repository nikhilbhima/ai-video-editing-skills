# The beat clock

`scripts/cutgrid.py` lays every cut on the music's beat grid: which frame each picture starts on,
how many pictures the run needs, and a shutter tick on every fast cut. Picture and sound read the
same file (`cuts.json`), so a cut can never drift off its beat.

## Contents

- Measure the take first
- The plan
- The fast clock
- Never open on a hold
- After the brand's circle
- Other tempos
- The two worked examples
- Ticks

## Measure the take first

```bash
python3 ../video-core/scripts/beatgrid.py audio/take.wav            # BPM and first beat (100 to 140 BPM)
python3 ../video-core/scripts/shape.py audio/take.wav               # where the drops are
python3 ../video-core/scripts/onsets.py audio/take.wav 10 20 3 --low --rise   # the drop to the millisecond
```

Start the film's music at the drop, so beat 0 is the drop and frame 0 is the first picture. If the
first beat sits a little after 0 (26 ms, say), pass it as `--first-beat 0.026` and add `--zero` so
the first picture still starts on frame 0.

## The plan

`--plan` is a list of sections, each `kind:beats`:

| Section | What it does |
|---|---|
| `hold:2` | One picture held for 2 beats. Reads as a slow start: never open on it. |
| `1:4` | One picture a beat, for 4 beats. |
| `2:4` | Eighths: two a beat, for 4 beats. |
| `4:4` | Sixteenths: four a beat, for 4 beats. |
| `flicker:2` | Two frames a picture, for 2 beats: the last rush before the hit. |
| `fit:2` | Whatever pictures are left (`--images N`) shared evenly over 2 beats. |

The hit, where the brand's circle lands, is the beat after the last section. The script prints each
section's frames, the hit frame and how many pictures to find, and warns if any picture gets a
single frame: under 2 frames a picture does not register.

## The fast clock

The default plan, `2:4,4:7,flicker:1`: open on the drop with eighths for 4 beats, then sixteenths
for 7, then a beat of two-frame flicker, and the brand's circle on beat 12. At 130 BPM and 30 fps
that is 43 pictures and the hit at 5.53 s (frame 166).

```bash
python3 scripts/cutgrid.py --bpm 130.01 --loop-bars 5 --out film/cuts.json \
  --ticks tick_001.ogg --events-out film/audio/ticks.json
```

- **Fast from frame 1, then faster, then the hit.** Each section cuts faster than the one before,
  and the ticks rise with it, so the speed-up is felt, not just seen.
- **The brand lands on the music's structure:** a section change, never in the middle of a bar.
  Beat 12 is exactly 3 bars after the drop.

## Never open on a hold

A first clock of `hold:2,1:4,2:4,4:4,fit:2` (the first picture held 2 beats, then quarters, the
brand on beat 16 at 8 s) reads as a slow start, and a year under every picture made it slower. The
same 43 pictures on the fast clock land the brand 2.5 s sooner, and frame 1 is already moving.

## After the brand's circle

- The brand's circle holds for 4 beats (beats 12 to 16) and pulses to the music's low end.
- The music stops dead on beat 16 with one end impact.
- A hard cut to the end frame (the brand's circle with the URL under it), held to the end: beats
  16 to 20, 1.85 s at 130 BPM.
- `--loop-bars 5` makes the film exactly 5 bars (277 frames at 130 BPM), so a loop restarts on a
  downbeat. See `sound-and-loop.md`.

The frame of any beat is `round((first_beat + beat * beat_s) * fps)`, with all three values in
`cuts.json`. Compute the brand's last frame and the end that way, not by adding rounded frame counts.

## Other tempos

The plan counts beats, so the picture count stays the same at any tempo; only the seconds change.
At 120 BPM the default plan still needs 43 pictures and lands the hit at 6.0 s (frame 180); its
eighths are 7 or 8 frames and the flicker's last picture gets 3. Read the hit's time from the
printout before you pick a take: the slower the take, the later the brand arrives.

## The two worked examples

These are the fixtures in `tests/test_cutgrid.py`. If you change `cutgrid.py`, run
`python3 -I tests/test_cutgrid.py` from the repo's root and keep them passing.

**Circles through history, ending on a brand mark.** 130.01 BPM, the drop on frame 0, the default
plan `2:4,4:7,flicker:1`:

- 43 pictures, with no gap between any two cuts.
- The first four eighths are 7 frames each; every flicker picture is 2 frames.
- The hit on frame 166 (5.53 s); 5 bars = 277 frames, a 9.2 s loop.

**The wheel from 3500 BC to today, first clock.** 119.95 BPM, first beat 0.026 s, 43 wheels,
`--plan hold:2,1:4,2:4,4:4,fit:2 --images 43 --zero`:

- The first wheel runs from frame 0 for 31 frames (the hold).
- The last 14 wheels share the final 2 beats (`fit`), none under 2 frames, the last one ending
  exactly on the hit.
- The hit on frame 241 (8.03 s).
- 30 ticks (16 sixteenths plus 14 in `fit`), pitch rising from 0.85 to 2.0.

This first clock is the slow start described above; the wheel film was rebuilt on the fast clock.

## Ticks

`--ticks FILE --events-out ticks.json` writes one `mix.py` event per fast cut (sixteenths, flicker
and fit), rising as the cuts speed up:

- playback rate 0.85 to 2.0 (higher and shorter),
- gain -7 to -1 dB,
- high-passed at 1.5 kHz, and not ducked.

The file path is written as given, and `mix.py` reads it relative to its timeline JSON, so copy the
tick next to the timeline first (`../video-core/assets/sounds/kenney/tick_001.ogg` is a CC0 tick).
Add the events to the timeline's `events` list. Ticks at -10 dB were buried under a hard take;
check every one with `mixcheck.py` (`sound-and-loop.md`).
