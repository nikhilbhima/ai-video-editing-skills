# Sound: paper you can hear

Read `../video-core/references/sound.md` first: music, voice, the mix, loudness and the master are
there, and `../video-core/scripts/mix.py` places every sound from the same timeline the picture
reads. This file adds what is particular to paper: which sound goes with which gesture, where to
get it free, and how loud.

## Contents

- The palette
- Rules
- Making paper sounds
- Music for this style
- An example in mix.py

## The palette

| Gesture (motion.md) | Sound | Where to get it free |
| --- | --- | --- |
| A piece lands (drop on, pop) | a soft dry tap | `impactWood_light_000.ogg`, `_002` or `_004` in `../video-core/assets/sounds/kenney/` (CC0), slowed and darkened (below); or `drop_001.ogg` for a small piece |
| A piece slides in, a slide-over | a short paper slide | `whoosh_short.wav` from `../video-core/scripts/sfxgen.py`, low-passed at 2.5 kHz, 12 dB down; or a CC0 paper slide |
| A torn rip, tear away | a tear | a CC0 recording from Freesound (filter by CC0), or the synth below |
| A page or map card turns, a peel | a page turn | `pageTurn` from `@remotion/sfx` (CC0) |
| A label types on | typewriter keys | `click_002.ogg`, `click_003.ogg` (CC0) on every 2nd or 3rd letter, or `key_hard.wav` from sfxgen |
| A stamp | a thud with a top | `sub_hit.wav` from sfxgen 18 dB down, with `impactWood_light_002.ogg` as a layer |
| A circle or arrow draws on | a marker squeak | a CC0 marker recording, very quiet, or nothing |
| Tape goes on | a short tape pull | a CC0 recording, or a 0.2 s slide |
| A camera push into a photo | air | `whoosh_long.wav` from sfxgen, 14 dB down, its peak on the cut |

Freesound files are free of conditions only when they are CC0; others need a credit or forbid paid
use (`../video-core/references/licenses.md`). List every effect in SOURCES.md like a picture.

## Rules

- **One sound per gesture, then silence.** A group of five pieces landing in a stagger gets two or
  three taps (the first, the biggest, the last), not five.
- **At most about four paper sounds a second,** and none closer than 0.25 s, or the track turns to
  rustle.
- **On the step it lands:** place a tap at the element step where the piece reaches its rest
  (`align: onset`), not at the start of its move. A slide or whoosh peaks on the arrival or the cut
  (`align: peak`).
- **Quiet, low and dull.** Paper sits 12 to 18 dB under the voice and 16 to 20 dB under the music's
  loudest moment. Low-pass paper at 2 to 3 kHz and cut it below 150 to 200 Hz. Every round of
  listening on paper sound asks for "quieter, lower, duller"; start there.
- **Pan with the picture:** a piece landing on the left plays a little left (pan -0.2 to -0.3).
- **No effects under a quiet line.** When the voice says the thesis, the paper stops.
- The room: one small shared reverb for all effects (`room` in mix.py) makes them sound like one
  table. Keep the send low, about -14 dB.

## Making paper sounds

**From the Kenney taps** (CC0, already in video-core). In mix.py an event can slow and darken a file
on the fly: `"rate": 0.8, "lp": 2400, "hp": 180`. The same with ffmpeg, to audition one:

```
ffmpeg -i ../video-core/assets/sounds/kenney/impactWood_light_002.ogg \
  -af "asetrate=44100*0.8,aresample=48000,lowpass=f=2400,highpass=f=180" tap.wav
```

Vary the three taps and the rate (0.75 to 0.9) so no two landings in a row sound the same.

**Synthesized paper** (no files at all): the papercraft skill (github.com/xikhar/papercraft, MIT)
ships `paper-sound.js`, a seeded paper-flap and footstep synth with an offline render to WAV, tuned by
ear to soft and low. Its starting points for other paper sounds, untested by that skill: a slide is
its gated noise bed alone for 150 to 400 ms in a 1.5 to 2.5 kHz band; a tear is crackle clusters
whose rate rises over 0.2 to 0.6 s; a crumple is 0.3 to 1 s of dense clusters in a wider band.

**Recorded by the user:** tearing a sheet of printer paper, sliding a card on a table and tapping a
photo down, close to a phone's microphone in a quiet room, is often the best paper sound there is.
Ask; it takes two minutes.

## Music for this style

- Light and rhythmic, documentary rather than trailer: pizzicato strings, a felt piano, a ticking
  pulse, brushed drums. 90 to 110 BPM.
- No drop. The film's peaks are the payoff line and the close, carried by the picture and the voice.
- Let the music breathe in the pause before the payoff (0.3 to 0.75 s, motion.md), then return.
- Sources and licences: `../video-core/references/sound.md` (generated music, CC0 libraries, a
  user's own track).

## An example in mix.py

Three events from a timeline, a piece landing at 2.35 s on the left, a tag typing on, and a torn rip
at 8.0 s:

```json
{"at": 2.35, "kind": "sfx", "file": "../../public/audio/kenney/impactWood_light_002.ogg",
 "align": "onset", "gain": -16, "rate": 0.8, "lp": 2400, "hp": 180, "pan": -0.25},
{"at": 3.10, "kind": "sfx", "file": "../../public/audio/kenney/click_002.ogg",
 "align": "onset", "gain": -22, "lp": 3000},
{"at": 8.00, "kind": "sfx", "file": "../../public/audio/sfx/tear.wav",
 "align": "onset", "gain": -14, "lp": 2800, "hp": 200}
```

Then run the core's mix check (`../video-core/scripts/mixcheck.py`) and listen on a phone speaker
before showing the user.
