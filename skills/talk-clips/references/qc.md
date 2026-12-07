# QC frame by frame, and the before-and-after

A talk clip fails on things a quick watch misses: one frame on the wrong crop, a word that lands late,
a letter the head eats. Check by numbers first, then words, then eyes. The core finish checks in
`../video-core/SKILL.md` still apply; this guide adds the ones a talk clip needs.

## Contents

- Check the render exists
- The numbers
- The words
- The eyes
- Layers measured alone
- A before-and-after for a stakeholder
- A quality change as a still
- A before-and-after posted publicly

## Check the render exists

Before checking anything, make sure the file you are about to check is the new render: compare the
output's modified time with the clock, and search the whole render log for a traceback or error.
Reading only the last line of a log once hid a crash, and the previous file went to the user.

## The numbers

Run `clipqc.py` on the final and on the plate under it:

```
python3 ../video-core/scripts/clipqc.py out/final.mp4 --hold-from 51.86 --voice-to 50.5
python3 ../video-core/scripts/clipqc.py plate.mp4 --hold-from 51.86 --no-audio
```

It checks the file (size, 30 fps, BT.709 tags), loudness and true peak, clipped samples, dead air,
black frames, a frozen picture (two repeats in a row; a 24 fps source on a 30 fps timeline repeats one
frame in five, which is normal) and single odd frames (a jump into a frame and straight back out).
Graphics moving over a frozen plate hide a freeze, so the plate gets its own run, or pass `--region`
for the speaker's face.

Look at every flag. A slab popping in or a jump cut on a gesture is meant; a stray frame is not. On one
clip that looked ready, it found three first-of-shot frames on the wrong crop that four rounds of
watching had missed.

## The words

Re-transcribe the final's audio and diff it against the caption words:

```
ffmpeg -y -i out/final.mp4 -vn -ac 1 -ar 48000 out/final.wav
python3 ../video-core/scripts/words.py out/final.wav            # writes out/final.words.json
```

```python
import difflib, json, re
norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower())
cap = json.load(open("edit/edl.json"))["words"]           # what the captions show
heard = json.load(open("out/final.words.json"))["words"]  # what the final says
a, b = [norm(w["w"]) for w in cap], [norm(w["w"]) for w in heard]
for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
    if op != "equal":
        print(op, a[i1:i2], "->", b[j1:j2])
        continue
    for i, j in zip(range(i1, i2), range(j1, j2)):
        if abs(cap[i]["a"] - heard[j]["a"]) > 0.12:
            print(f"{cap[i]['w']!r} caption {cap[i]['a']:.2f} s, voice {heard[j]['a']:.2f} s")
```

Both lists should match except the other person's words (heard, never captioned). A caption more than
about 0.12 s off its word is a transcriber slip: fix the word's time in the transcript and rebuild.

## The eyes

- A 2 fps contact sheet of the whole clip:
  `python3 ../video-core/scripts/filmsheet.py out/final.mp4 out/sheet.jpg --fps 2`
- Every join and the ending at full frame rate:
  `python3 ../video-core/scripts/filmsheet.py out/final.mp4 out/join-12.jpg --from 11.6 --to 12.4 --fps 30`
- The ending: the mouth closed and staying closed for 1 s or more, the logo on a downbeat, no hit over
  the last word.

## Layers measured alone

Eyes on a contact sheet miss a letter's edge. Render each layer alone on a transparent background and
measure it in Python, every frame:

- The word behind the head, solid versus as clipped: any lost glyph pixel is a cut letter.
- The person's alpha over the word: how much of each letter the hair covers, and the margin to the
  frame's edges (about 90 px at the word's biggest).
- The caption text, keyword and box layers: one line, inside the safe area, the keyword fully inside
  its box, how long each line holds after its last word (about 0.2 s).

A composition prop that switches layers off (`qc: "person"`, `qc: "caps-text"`) does this without a
second project.

For a cut-out, compare each frame's dropped pixels against the clean plate and look at the worst frames
at 1:1 on the new background. Show the user before-and-after crops of the hard spots (the mic, the
fingers, the hair).

## A before-and-after for a stakeholder

When someone else will judge the edit, deliver a side-by-side:

- the same line starting together in both panels, the original muted, the new cut's audio playing.
  Two panels that start at t=0 on different lines show nothing;
- the original cut on the edit's own clock (the same edit list), frame-exact. Cutting it piece by piece
  with ffmpeg `trim` rounds each piece, and 16 pieces drifted 7 frames;
- landscape for a meeting screen, two 9:16 panels at the same size, one word over each ("Original",
  "Edit") and nothing else on the screen. Sub-labels and a note under the panels ("one zoom, no
  edits", "vertical cut for social") read as machine-made to a marketing team;
- the original gets one fixed zoom and crop for the whole clip, about the edit's usual zoom, nothing that
  follows the speaker, no other change. A 16:9 original next to a 9:16 cut is not a fair comparison,
  and a looser full-height crop still reads as unfair.

One command does all of it from the edit list:

```
python3 scripts/compare.py --source talk.mp4 --edl edit/edl.json --edit out/final.mp4 \
    --out out/side-by-side.mp4 --box 882,0,607.5,1080 --font Medium.woff2
python3 scripts/compare.py ... --still 33.2 --out check.png        # one frame, to check the layout
```

Pick `--box` from the speaker's median face x over the whole clip, at the edit's usual zoom (full height
for a close-up source). Past the edit list, the original holds its last frame while the cut's end card
plays: an upload's own outro cropped to 9:16 would show half a logo.

## A quality change as a still

For a quality change (a softer upscale, a regrade): the same moment at full frame, three panels: the
original, the version they saw, the new one. Outline the new one in the brand's colour and grey the
other labels, so the reader sees at a glance which one to look at.

## A before-and-after posted publicly

A before-and-after for an editor's showcase or portfolio post is a different format: a smaller BEFORE
card, often greyscale, set behind and offset from a larger AFTER card, both with drop shadows and a pill
label, on a plain ground, the edit's sound playing. It sells the craft. Never send it to a stakeholder,
who needs the fair, same-size comparison above.
