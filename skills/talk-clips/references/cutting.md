# Cutting the voice, the picture and the ending

The voice is cut first, on the waveform, as an edit list. That one list then drives the picture, the
captions and the sound, so the three can never drift apart.

## Contents

- The edit list
- Cutting the voice
- Fillers and jump cuts
- Never freeze the speaker
- Cleaning and levelling the voice
- A multi-camera studio source
- Full vertical, every frame
- Music and the end card
- Never land a hit on a spoken word
- Render settings

## The edit list

One JSON drives the sound, the picture and the captions:

```json
{
  "seconds": 51.9,
  "pieces": [
    {"src": 739.83, "dur": 1.936, "at": 0.0,   "kind": "speech"},
    {"src": 744.10, "dur": 0.08,  "at": 1.936, "kind": "pad"},
    {"src": 801.40, "dur": 4.4,   "at": 47.5,  "kind": "end", "hold": true}
  ],
  "words": [{"w": "Most", "a": 0.12, "b": 0.31}]
}
```

- `src`: where the piece starts in the source, in seconds. `dur`: its length. `at`: where it lands on
  the edit's clock. `kind` is a label for you (speech, a pad of room tone, the end).
- `"hold": true` shows the piece's first frame for its whole length. Only ever under the end card.
- `"vdelay"` delays the picture of one piece (`footage-fixes.md`, Lip sync drift).
- `words` are the caption words on the edit's clock (`w` the word, `a` start, `b` end), the same format
  `../video-core/scripts/words.py` writes.

After every change to the list, re-transcribe the edited voice and compare it word by word with the
source (`qc.md`, The words).

## Cutting the voice

- Never cut at transcript word times. whisper.cpp word ends can be a second off; a cut there clips the
  last syllable, and viewers hear it at once.
- Find the pauses on the waveform:

  ```
  python3 ../video-core/scripts/silences.py talk.wav 140 190.7
  ```

  It measures RMS in 20 ms windows every 5 ms and lists each quiet run with its deepest point. Cut at
  the deepest point.
- Shorten a pause by removing its middle and keeping 60 to 120 ms on each side.
- Numbers that worked on a studio podcast:
  - pieces cut inside quiet runs measured on that 5 ms RMS map;
  - pauses over about 0.32 s shortened to 0.22 s;
  - 10 ms fades at every join, 25 ms crossfades where a cut sits on a soft consonant;
  - a pad of the room's own quiet where two pieces would otherwise touch.
- Out: "uh", stutters, a self-correction, the other person's "Absolutely". Kept when they run straight
  into the next word: the other person's "Mm-hmm" under the speaker (heard, never captioned).
- Keep a pause whole when the speaker's head moves through it. Trimming half a second of pause on a
  close-up made the head jump: a frame difference of 6.8 at the cut, against about 2.4 while they talk.
  Measure the picture across the cut before shortening a pause, not only the sound.

## Fillers and jump cuts

- Transcribers put the start of each "uh" 80 to 110 ms late, so a cut at its time leaves a sliver of it.
  Cut on the waveform instead: from the dropped word's real onset (the first rise above the floor
  + 15 dB after the previous word) to the next kept word's onset.
- Never let that cut-in land after the kept word's own start. A soft first sound ("for", "the", "it")
  reads as quiet, and the onset search can land on its vowel and eat the word. Clamp the cut-in 30 ms
  before the word, check every kept word still shows in the captions, and re-transcribe the edit.
- The transcriber also slips on small words: one returned an "a" with no length 0.17 s after it was
  said, so its caption popped late. After the edit, check each caption word's start against the
  waveform (an onset after a quiet run) and fix the word's time in the transcript, not in the
  composition, so a rebuild keeps it.
- On one fixed camera, each removed filler makes the head jump. Hide it with a 5-frame morph cut:
  compute optical flow both ways between the last frame before the cut (A) and the first after it (B)
  with OpenCV's DIS flow (`cv2.DISOpticalFlow_create`). For in-between frame i of 5, at t = i/6, warp A
  by -t times the A-to-B flow and B by -(1-t) times the B-to-A flow (`cv2.remap`), then blend
  (1-t)A' + tB'. A plain dissolve showed two pairs of glasses on the bigger jumps.
- Across a big gap (a new topic, another part of the talk) use a plain cut. A morph between two
  different poses warps the face.

## Never freeze the speaker

- Never hold a frame mid-clip, even for 0.2 s to cover a pause. A held frame reads as the clip ending
  early.
- Join with a plain cut and a short pause (about 0.2 s). Keep any room-tone pad under 0.1 s where the
  source goes straight on, so the lips barely move.
- Held frames belong only under the end card.

## Cleaning and levelling the voice

- A studio lavalier needs only a high-pass (70 Hz), gentle compression (about 2.5:1) and a limiter:

  ```
  ffmpeg -i voice.wav -af "highpass=f=70,acompressor=ratio=2.5:threshold=-20dB:attack=10:release=150,alimiter=limit=0.89" voice-clean.wav
  ```

- Stage and conference audio carries the hall's echo. Clean it before anything else, or the voice
  sounds like someone in an empty room. Free on a Mac, Apple's Voice Isolation offline (the unit Final
  Cut uses):

  ```
  swift ../video-core/scripts/isolate.swift talk.wav talk-iso.wav 85
  ```

  At 85% wet it cut the echo after words by about 14 dB on a stage headset mic (a paid cloud isolator
  managed about 8 dB). At 100% it smeared a key word ("actually" heard as "officially"): re-transcribe
  after cleaning, and lower the mix if any word changes. Trim the unit's latency (about 46 ms at 48 kHz)
  so the cuts stay on the picture.
- Even out the voice before the mix (`acompressor`, then `alimiter`). A talk's peaks otherwise push the
  master limiter into audible pumping. Compress after the clean-up, gently (about 2.5:1): heavy makeup
  gain on a roomy voice lifts the echo between words.

## A multi-camera studio source

A studio podcast cuts between a close-up camera, a two-shot and a wide. Crop each camera shot like a
locked-off vertical camera, never with a crop that drifts after the face:

```
python3 scripts/reframe.py --source talk.mp4 --edl edit/edl.json --work edit/reframe \
    --out plate.mp4 --shots shots.json --pick right --tail 4.4
python3 scripts/reframe.py ... --dry        # stop after shots.json to check the crops first
```

- One fixed crop per shot, from the median of the speaker's face boxes, with a little look room on the
  side they face: the close-up at full height (1.78x), the two-shot zoomed 2.8x (soft, but it reads on
  a phone).
- In a two-shot the guest's face can be the bigger one: say which side the speaker sits (`--pick
  right`).
- A flash of another camera under 0.2 s (a pad running past a source cut) repeats the frame before it.
  Anything the composition does per shot (a slow push) must carry straight through it: a push restarted
  on the flash stepped the held frame 4.5% smaller.
- A piece that starts a few frames before the source cuts camera holds the frame before the jump until
  that cut, so no 4-frame jump shows.
- Look shots up by frame number, never by rounded time. Shot times rounded to 1 ms (3.2667 s stored as
  3.267) handed the first frame of three shots the previous shot's crop: a one-frame flash of the
  speaker at the frame's edge that survived four cuts and showed only in the final QC.
- The same slip hides in the composition: a punch-in written as "until 3.3 s" zoomed the next shot's
  first frame. Tie a per-shot effect to the shot it belongs to (the shot object from `shots.json`, or
  its frame range), never to a typed time, and compare times with a millisecond of slack.
- Encode the plate with a keyframe every few frames (`-g 6 -bf 0`; `reframe.py` does). A renderer
  seeking a plate with long keyframe gaps timed out.

## Full vertical, every frame

- No 16:9 band with a title above and captions below. In a vertical feed it reads as a repost.
- Close-ups crop to 9:16 cleanly; a two-shot wide does not (a 2 to 3x upscale, soft).
- Every frame is full: the speaker, a graphic, or both. No empty or near-empty frames.

## Music and the end card

- Generate two or three music takes, measure each (`python3 ../video-core/scripts/beatgrid.py take.mp3`),
  and arrange the chosen one by hand on the edit's clock so the drop lands on the payoff. Music models
  ignore the section lengths you ask for.
- Under the speaker's opening line, no texture sounds (typing ticks, flaps): they read as stray
  background noise. The first seconds are the voice and the music.
- The end card lands on the music:
  1. Let the real frames play until the action resolves (the hands meet).
  2. Dim, blur and push in slowly over about 1.25 s while the last bar plays.
  3. The logo lands on the next downbeat, with the brand's logo sound and a hit cut from that same
     downbeat of the score (slice about 0.5 s of the take from the downbeat, add a little reverb so it
     rings).
  4. Fade to black.
- A slate 0.2 s after the last word, or music fading out mid-groove, reads as abrupt.

## Never land a hit on a spoken word

A loud hit never overlaps a spoken word, least of all the last one. A closing door's clunk timed to the
picture buried the clip's last word.

- Measure where the word really ends (its energy on the waveform, not the transcript's end time).
- Start the hit about 0.1 s after that.
- If the picture event sits earlier, slow the action so it lands on the cut to the end card, with the
  hit peaking on that cut.

## Render settings

- Render the picture muted, at the best quality the machine allows. In Remotion:
  `--muted --crf=10 --x264-preset=slow --color-space=bt709`, about 25 Mb/s for 1080x1920.
- Build the sound with `../video-core/scripts/mix.py` from the same edit list, then
  `../video-core/scripts/master.py` to -14 LUFS with the true peak under -1.5 dBTP.
- A transparent cut-out clip plays in Remotion as `<OffthreadVideo src={staticFile("person.mov")}
  transparent />`; without the flag the alpha turns black.
