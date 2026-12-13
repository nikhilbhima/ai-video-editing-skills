# Sound: music, voice, effects, the mix

You can't hear. Everything here is measured, and the user picks by ear. `CORE` is the video-core
folder (`workflow.md`).

## Contents

- Music: prompts, takes, picking, re-cutting
- Music prompt library
- Voice: lines, takes, names, timings
- Landing words on screen
- Sound effects
- Sound effect prompt library
- The mix
- Effects that read over the music
- Mastering
- Gotchas

## Music: prompts, takes, picking, re-cutting

**Prompt** like a producer's brief: genre, exact BPM and meter, instruments, energy shape,
"instrumental, no vocals", and how it ends. Never name a real artist or song (an error, or a
copyright refusal). Models ignore section timestamps ("a drop at 6 seconds"): describe the shape
and fix the timing by re-cutting. Ask for 10 to 20 % more length than the film needs. Generate 2 to
4 takes, one or two at a time; never repeat a call to "retry", it charges again.

**Composition plans.** `scripts/music.py` sends a sectioned plan, validated first (every section
3,000 to 120,000 ms; under 3,000 the API answers HTTP 422). Lengths are sometimes held and sometimes
not: an impact asked for at 8.0 s landed at 8.027 s, a drop asked for at 3.5 s came at 7.4 s, two
takes asked for a drop at 4 s both dropped at 8.05 s. Measure every take.

**Measure:**

```bash
python3 $CORE/scripts/beatgrid.py take.mp3 100 160      # exact BPM, first beat, downbeat
python3 $CORE/scripts/shape.py take.mp3                 # loudness over time, likely drops
python3 $CORE/scripts/onsets.py take.mp3 7 10 8         # the 8 strongest hits from 7 to 10 s
python3 $CORE/scripts/onsets.py take.mp3 14 18 4 --low  # bass-heavy drops (hi-hats ignored)
python3 $CORE/scripts/keyfind.py take.mp3               # key, low-end share, brightness
```

`beatgrid.py` is a comb search over tempo and phase; plain autocorrelation snaps different tracks to
the same wrong tempo. A prompt that says 120 BPM can come back at 139.7: always measure. If a take
drops late, start it late or early so its drop lands on your cut: with `beatgrid.py`'s downbeat, an
offset of (drop minus cut) keeps every beat on the same grid.

**Corporate or hype.** "Uplifting, elegant" cinematic electronic (soaring strings, plucked synths, a
piano motif) reads as slide-deck music. For a hype launch: hard trap or action hip-hop at about 145 to
150 BPM with a real drop. Render the same cut with two or three tracks and let the user pick.

**A library track as the score.** With no budget, a library track can carry the film if its own arc
fits. Measure each candidate per beat in three bands (under 140 Hz, mid, over 5 kHz) and pick the one
whose breakdown, build, drop and stops fall where the beats need them. Put it on the frame grid by
varispeed (pitch moves a few cents): 146.66 to 144 BPM is
`aresample=48000,asetrate=48000*144/146.66,aresample=48000:filter_size=64:cutoff=0.97`; at 24 fps,
144 BPM makes a beat exactly 10 frames. The user downloads library tracks; the files never go in a
shared repo (`licenses.md`).

**The user's own track.** Skip generation. Measure it, find its drop with `shape.py`, confirm with
`onsets.py`, and re-cut it. Long tracks often drop late (one 2-minute track dropped at 96 s): cut from
the bars just before the drop.

**No budget at all.** A public-domain recording under a voice (Kimiko Ishizaka's *Open Well-Tempered
Clavier*, CC0): choose where it starts so its last chord lands on the final hit. One short take can
carry a long stretch: cut it on bar lines with equal-power joins, and automate filters so it never
sounds looped (a high-pass that builds into a key line, a low-pass as the lights go down). Last
resort: a score written as notes in numpy on the film's own clock (every hit in place by
construction, within 4 ms); it sounds plain, you can't judge it, so say so when you offer it.

**Letting the user pick.** Send the takes as files with one line each from the measurements: "A:
120 BPM, drop at 8.2 s, darker, big low end"; "B: 120 BPM, drop at 7.5 s, brighter". Don't describe
how they "sound": you are guessing. Takes must differ where a listener hears it (melody,
instruments, tempo or key); a take that changes only the drums for 8 s sounds like the same track.
Name one file as the pick and the other as the alternate.

**Re-cutting on the hits.** The story needs the drop at 8.0 s; the take drops at 8.216 s. Re-cut the
take, don't move the story: find the hits (`onsets.py`), write `pieces.json` (which slice plays at
which film time), then `python3 $CORE/scripts/recut.py take.mp3 pieces.json score.wav`. It splices
with 12 ms equal-power crossfades and reports the step at each join; a large step means a click.
Splice a few ms before a hit, in the quiet dip, never inside a sustained note. War-drum tracks have
ghost notes about 0.09 s before each pulse: splice before the ghost.

**An ending that lands.** Don't fade the score where the voice stops: put the end card on the next
downbeat after the last word, let the bar play under the held picture, and end on a hit cut from the
same take (about 0.5 s from a downbeat, through a short reverb with `afir`, the bed faded 10 ms
before it). It is the take's own sound, so it never sounds pasted on. Music faded mid-groove, or a
slate 0.2 s after the last word, reads as abrupt.

## Music prompt library

"Measured" is what the take came out at by `beatgrid.py`.

- **Industrial trailer** (45 s; measured about 139.7 BPM, re-cut on its hits): Dark, heavy, epic
  industrial trailer music, instrumental, enormous and aggressive. Opens ominous and sparse: a low
  distorted drone, deep sub-bass hits, metallic scrapes, a slow pounding war-drum heartbeat, tension
  tightening with a rising synth siren. Then a hard stop into one second of dead silence. Then a
  crushing drop at 120 BPM: brutal down-tuned distorted synth bass and chugging low guitars, pounding
  taiko and industrial metal percussion, huge snarling brass-like synth stabs, relentless and
  triumphant. Ends on one final massive impact with a long ringing metallic tail.
- **Premium launch, darker** (42 s; measured exactly 120 BPM, drop at 8.2 s, not the 6 s asked):
  Sleek, confident modern electronic instrumental at exactly 120 BPM in 4/4, crisp high-end
  production. 0 to 6 seconds: sparse and tense, a soft ticking hi-hat, a muted plucked pulse and a low
  sub swell rising into one beat of silence. At 6 seconds a punchy drop: deep warm analog bass, tight
  kick and snappy claps, clean bright synth stabs and airy pads, an uncluttered mid-range. Around 24
  seconds a one-bar filtered breakdown, then the groove returns fuller with a shimmering arpeggio,
  building to one big final hit at about 34 seconds that resolves into a warm sustained chord ringing
  out to the end. No vocals.
- **Premium launch, brighter** (42 s): Premium cinematic electronic instrumental at exactly 120 BPM,
  optimistic and polished. Opens quiet and suspenseful for 6 seconds with a felt piano pulse, ticking
  percussion and a rising swell that stops dead for one beat. At 6 seconds a confident drop: deep sub
  bass, tight modern drums, bright plucked synth chords and a warm Rhodes, playful but grown-up,
  leaving space in the mids. A brief half-time breakdown near 24 seconds, then a bigger final section
  and a single cinematic impact at about 34 seconds, ending on a warm held chord. No vocals.
- **Dark minimal keynote** (came back at exactly 120.00 BPM): Instrumental, no vocals. Dark minimal
  electronic at exactly 120 BPM in 4/4: a heavy soft sub-bass pulse, tight dry percussion, a low tense
  synth drone and a sparse glassy bell motif, cinematic, confident and premium, building tension in
  waves with big satisfying impacts.
- **Feel-good feature reel** (120.00 BPM): Instrumental, no vocals. Upbeat modern electronic pop at
  exactly 120 BPM in 4/4: punchy clean drums with crisp claps, a bouncy round bass line, bright plucked
  synth chords and short sparkling arpeggios, confident and polished, made for a product feature reel.
  Starts on the beat with full energy, no intro, with a lift every eight bars.
- **Indie electronic** (120.00 BPM): Instrumental, no vocals. Upbeat minimal indie electronic at
  exactly 120 BPM in 4/4: tight handclaps, a bright plucked synth arpeggio, warm round bass, light
  glockenspiel accents, optimistic and catchy, crisp late-2000s production. Starts immediately on the
  beat.
- **Lo-fi bed** (a calm demo or a loop): Warm, gentle lo-fi hip hop at about 75 BPM with soft Rhodes
  chords, a muted upright bass, brushed dusty drums and light vinyl crackle. Bright but sleepy, a calm
  steady energy from start to end. Instrumental, no vocals.

What the takes taught: one model returned the asked BPM every time, another hit 120 once and 139.7
another time. Put "Instrumental, no vocals." first. For a feature reel ask "Starts on the beat with
full energy, no intro" so the first key press lands on bar one. Ask for a hard stop or one beat of
silence before the drop: it gives the picture a place to slam. A model "listening" to judge music
makes things up: narrow by measurement, let a human pick.

## Voice: lines, takes, names, timings

Use a voice for a hook or closing line, to show a voice product, or for languages (each said by a
native preset voice). No narrator over the whole film by default.

`scripts/tts.py` reads a lines file, one take per line, `name|voice|text`:

```
hook_a|<voice id>|Every idea starts as a scribble.
hook_b|<voice id>|Every idea starts as a scribble.
close_a|<voice id>|Now on <product>.
```

```bash
python3 $CORE/scripts/tts.py breeze refs/lines.txt audio/voice                              # free, local, Apple silicon
python3 $CORE/scripts/tts.py kokoro refs/lines.txt audio/voice --model-dir ~/.cache/kokoro   # free, local, any machine
python3 $CORE/scripts/tts.py mistral voices --lang en                                        # list presets
python3 $CORE/scripts/tts.py mistral refs/lines.txt audio/voice --hints refs/hints.json
python3 $CORE/scripts/tts.py elevenlabs refs/lines.txt audio/voice
```

Make 2 to 4 takes of each line (different voices or styles); existing takes are skipped. Use preset
voices only: some providers' lists include other people's cloned voices. Mistral voices take inline
tags such as `[pace=slow]`. Brand names get mangled: with Mistral pass IPA phoneme hints
(`{"Nginx": ["ɛ","n","dʒ","ɪ","n","ɛ","k","s"]}`); with ElevenLabs use a pronunciation dictionary or
spell the word as it sounds in that line. A wrong word in the transcript usually means a wrong
pronunciation.

`python3 $CORE/scripts/takes.py audio/voice` prints each take's length, speech start and end, median
pitch, pitch spread (more spread = more expressive) and a strip that shows fillers and pauses. Pick
the take with the right length and a clean start; let the user listen when the voice matters.

`words.py` writes `<take>.words.json` with each word's start and end: `whisper` (default, free,
local; it moves each word start to the real rise in loudness, usually within a frame), or
`elevenlabs` with `--text` (forced alignment, the most exact when the script is known). Then
`voicedata.py` packs onset, a per-frame level and the words into `src/data/voice.json`, and
`bands.py` gives per-frame frequency bands for visuals that move with the voice.

## Landing words on screen

- Each word appears at its spoken start, rising out of a small blur, and stays. On screen, a word
  lands at (the time the take starts in the film) + onset + word.a.
- Text runs a little ahead of the voice so it never feels slow: scale word times inside a line by 0.9.
- The brand word in the accent colour.
- A visual that moves with the voice reads the per-frame level, smoothed fast up and slow down.

## Sound effects

One effect per on-screen event that would make a sound. Every big word gets its own small sound: a
silent hero word reads as a mistake. Under a real speaker's opening line, no texture sounds (typing,
flaps): they read as stray noise. Prompt pattern: what it is, how close, how dry, how long; describe
the transient ("a sharp click at the very start") so it is easy to place. Phones play almost nothing
under about 300 Hz, so give each moment something in the mids and highs.

Free path, in the order to try: `python3 $CORE/scripts/sfxgen.py audio/sfx` (a 15-effect kit in about
a second; `--help` says how to align each); the 25 recorded CC0 files in `assets/sounds/kenney/`
(their README says what each is for); UI SFX (936 CC0 UI sounds in 12 packs: pick one pack for the
whole film so every click sounds like the same machine); the Openverse audio API with `license=cc0`
for a specific recorded sound (keep each source page for SOURCES.md). Then measure every file:
`python3 $CORE/scripts/sfxinfo.py audio/sfx` gives onset and peak, so a hit's peak (not its file
start) lands on the frame. A sound from the maker's own product (a WebAudio click on their site):
read its oscillators and noise and rebuild it in numpy. Effect packs sent by DM come with no
licence: don't use them.

### How dense: two real sound maps

A fast vlog edit carries far more effects than feels natural to write into a plan. @dmat.yt's
breakdowns (Instagram, watched) list every one, each named by what it sits on:

- A 32 s Lisbon travel edit, 21 effects, about one every 1.5 s: tram pass whoosh; clicks on flash
  cuts; low whoosh; whoosh on the zoom; clicks; low hit; thump; rumbling; crunch; clicks; car pass;
  car whoosh; click; bass hit; click; whoosh; whoosh; click; low hit; whoosh on the zoom out; a riser
  into the end.
- A 32 s "clicky" Vancouver vlog, 18 effects: riser and clicks; click; another click; mechanical ratchet;
  another ratchet; ratchet on a tile wipe; shutter; camera shutter; a click on each cut (x2); shutter
  click flicker; click; shutter click; mechanical ratchet; shutter on each cut (x2); whoosh
  transition; click on each cut (x2); shutter click flicker; whoosh on the last cut.

What to take from them: write the map as "sound on event" lines, one per cut, zoom or wipe; a thing
moving through the frame gets its own pass sound (a tram, a car); clicks and shutters on flash cuts
and flickers, ratchets on mechanical wipes; low hits and thumps carry the landings between the
light sounds; one family of sounds per edit ("clicky" is a choice); a riser into the end and a
whoosh on the last cut. Every one of these is in `sfxgen.py` or a CC0 pack; none needs a paid
library.

## Sound effect prompt library

Name (seconds, prompt influence): prompt. Influence 0.5 to 0.6 works; 0.5 s is the shortest.

- key_click (0.5, 0.6): A single crisp laptop keyboard key press, close-miked scissor switch click,
  clean and dry, no room reverb
- clatter_rise (3, 0.55): Dozens of plastic keycaps popping off a keyboard one after another, an
  accelerating cascade of light clicks building into a rushing whoosh
- land_tick (0.5, 0.6): Soft modern UI pop, a gentle tick as text appears, clean and minimal
- text_clean (0.8, 0.55): Quick digital erase swish, a short reverse zip, clean modern UI sound
- shimmer (1.2, 0.5): Sparkling shimmer sweeping left to right, bright glassy chime, quick and elegant
- flip (0.5, 0.6): Quick crisp flip tick, like a split-flap display card flipping once
- click (0.5, 0.6): A tiny crisp premium interface click, soft and tactile, very short
- whip_up (0.8, 0.55): Very fast whip pan whoosh upward, punchy air swish transition
- slide_swoosh (0.6, 0.55): Short smooth swoosh of a window sliding sideways, soft and airy
- whoosh (1, 0.5): One fast deep cinematic whoosh, low and heavy, a swipe past the camera
- reverse_swell (1.5, 0.5): Reverse cymbal swell rising into a sudden stop, cinematic tension
- sub_hit (2, 0.55): Deep cinematic sub bass impact with a sharp click transient at the very start
- impact (4, 0.6): Colossal cinematic trailer impact: a deep sub-bass boom, a heavy distorted metallic
  crash, and a long dark ringing tail
- final_hit (3.5, 0.5): Warm cinematic logo hit, a deep boom with a bright shimmering tail that rings out
- sting (4, 0.5): A final cinematic logo sting: one deep warm sub-bass thump with a shimmering metallic
  ring that decays slowly into silence
- slice (1.2, 0.6): A razor-sharp metallic blade slicing through the air, one fast bright whoosh
- doors (2, 0.6): Heavy steel doors grinding shut and slamming with a deep mechanical thud
- glitch (1, 0.6): A short aggressive digital glitch stutter with electrical crackle and a bass drop-out

## The mix

`scripts/mix.py` builds the whole mix from the film's timeline JSON (`--help` lists every field): one
music bed with start, fades and gain in dB, and a list of events, each a voice or an effect with its
time (seconds or a named time), alignment and gain. Voices default to `start`, so the file begins
where the picture expects; effects default to `peak` (a whoosh peaks on the cut); use `onset` for an
impact that starts on it.

Levels that worked:

- Voices levelled to about -15 dBFS RMS (title lines a little hotter).
- Music ducked about 10 dB under any voice, 60 ms in and 300 ms out. Under a talking head, the bed
  13 to 16 dB under the voice at every point. Measure on the stems, not the files: two takes of the
  same music can sit 8 dB apart.
- Effects on a picture event peak one frame after it.
- A loud hit never covers a spoken word, least of all the last one. Measure where the word really
  ends (its energy, not the transcript's end time) and start the hit about 0.1 s after.
- Never leave digital silence: a "silent" stretch needs a quiet bed of air or room tone, or it reads
  as a dropout. Check loudness per 0.5 s for holes near -70 dB.

## Effects that read over the music

In one measured first cut, each effect sat about 15 dB under the music where it landed, 9 moments
were buried even in their best octave, and 39 of 106 effects were almost all bass. X does not level
audio and its lowest stream is mono, so the mix that goes up is the mix people hear. Four tools in
`mix.py`, then a check:

- **A recorded top over a synthesized body (`layers`).** Put a recorded sound with highs on the same
  moment (from `assets/sounds/kenney/`, copied into the film's `public/audio/rec/`). A layer's attack
  lands on the main sound's attack. Cut the layer's lows (`"hp": 250`). Rotate two or three files and
  vary `rate`, so repeats are never identical.
- **The music steps back under the big moments (`dip`).** Mark the few hits that carry the story
  `"dip": true`: the music drops 2 dB overall and 6 dB between 800 and 5000 Hz for about 0.15 s, then
  comes back over 0.45 s. It is drawn from the event times, so it cannot pump. Five dips in a 21 s
  film worked.
- **One room for every effect (`room`).** A short shared reverb (0.6 s, 15 ms pre-delay, return cut
  below 400 Hz and above 8 kHz, sends at -12 dB). Bass sounds stay dry on their own. Fast runs
  (typing) get a smaller send (-18), or they smear.
- **One fixed gain for loudness.** `mix.py` sets -14 LUFS with one gain and a limiter that holds only
  the peaks that would go over (ffmpeg's loudnorm, kept behind a flag, turns the biggest hits down
  when the sum is hot). It prints how many moments it held and warns when one is over 4 dB.

Then `python3 $CORE/scripts/mixcheck.py src/data/timeline.json`: every moment against the music under
it, in its best octave above 300 Hz (more than 10 dB under is buried, 6 to 10 dB under is faint), plus
bass-only effects, limiter holds over 4 dB, the share under 300 Hz and low-mid build-up. Fix buried
moments first: a layer, then a dip, then gain. One film went from 9 buried and 9 faint to 0 and 6.
Don't chase every faint one: every effect loud is the "slot machine" people complain about. Give the
user the old and new file and let them say.

## Mastering

Render the picture `--muted`, then
`python3 $CORE/scripts/master.py film.mp4 film-master.mp4 --audio mix.wav`: the mix goes on trimmed to
the exact picture length, untouched if it is already at -14 LUFS, true peak under -1.5 dBTP after the
encode. Then check the delivered file, not the WAV:
`ffmpeg -hide_banner -i film-master.mp4 -af ebur128=peak=true -f null - 2>&1 | tail -12`, and
`onsets.py --low --rise` around each planned hit (within one frame).

## Gotchas

- Rate limits at about 3 music jobs at once, and "insufficient funds" mid-session, happen. Keep a
  second provider or a library track as the fallback in the plan.
- Through an MCP connector, a sound-effect node can default to 1.0 s: set its duration before running
  anything longer than a hit. Music can come back with vocals: check each take.
- A real person's voice (a podcast, a talk) peaks hard: compress and limit it on its own first, or the
  master limiter pumps on every loud syllable.
- A copyright filter can refuse a music prompt at no charge, and a speech guardrail can refuse a long
  literary sentence in some languages: reword, or use shorter clauses.
- A loud score buries narration: level speech first (`mix.py` levels every take), then duck.
- Bass-only sounds are silent on a phone (layer a recorded top); reverb on bass or on a fast run of
  clicks turns to mud (keep bass dry, runs nearly dry).
- Adding a section late: whole bars, every later time moved by the same amount.
- A clip's picture can end before its sound: hold the true last frame, never freeze past it.
- A big hit effect on the music's own hit sounds like two hits (a flam) when the two attacks sit a
  few milliseconds apart. Drop the effect; the music's hit is the hit. If that hit sits off the
  frame you cut on, measure its attack (`onsets.py --low`) and insert the difference as silence in
  a quiet spot just before it, so everything after moves together.
- A run of repeated effects (ticks, swooshes, one per beat) adds up under the master limiter. Keep
  its deepest hold (printed by `mix.py` and `mixcheck.py`) under about 3 dB: lower the run's gain
  per event, or drop every other one, rather than the music.
