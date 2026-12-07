---
name: talk-clips
description: Use when someone wants a short vertical clip cut from a podcast, talk, interview, webinar or recorded video call ("clip this episode", "make a Short or Reel from this talk", captions over a speaker). Finds the line, cuts the voice on the waveform, reframes to 9:16, adds word-by-word captions and checks every frame. Not for a product launch film or a screen recording demo.
license: MIT
compatibility: Needs the video-core skill, ffmpeg and Python 3.10+ with numpy and Pillow. macOS for the free Apple Vision tools (faces, cut-outs, voice isolation). Node 22+ with Remotion or HyperFrames only when graphics go over the speaker.
metadata:
  kind: "style"
  engine: "ffmpeg, python"
  status: "draft"
  preview: ""
  example: ""
  learned-from: "original"
  author: "nikhilbhima"
---

# Talk clips

A short vertical clip cut from footage that already exists: a founder podcast, a conference talk, a
remote interview over a video call. The voice and the face are given; the edit has to make the
speaker's own words land. Best for one strong line with a payoff, 30 to 50 s, for Shorts, Reels,
TikTok, X or LinkedIn. Not for a film built from scratch around a product (`product-film`) or a recorded
software run (`screen-demo`).

The bar: it should look like a professional editor cut it by hand. Restraint is fine. Real footage,
clean captions, a few punch-ins, a grade and good sound beat generated objects that read as AI.

The cut, the reframe and every check run on ffmpeg and Python, so a plain clip needs no Remotion
licence. Graphics over the speaker are built in an engine: Remotion is free for individuals and
companies of up to 3 people and needs a company licence beyond that; HyperFrames (Apache-2.0) is the
alternative.

## Before you start

Read `../video-core/SKILL.md` first. It holds the rules every style follows (ask before installing or
spending, true facts only, check every cut, never post for the user), the plan, the sound and the
finish. If `video-core` is not installed next to this skill, stop and tell the user to run:

```
npx skills add nikhilbhima/ai-video-editing-skills --skill video-core
```

All paths below are relative to this skill's folder: `scripts/` is this skill's own,
`../video-core/scripts/` holds the shared tools.

## What you need from the user

- **The source** at its best quality: the full episode or talk, not the published short (a short is
  often an upscale with captions burned in). If they only have the short, find the long version by its
  title and set.
- **The rights.** The clip belongs to whoever posted the episode. Editing it for them is fine;
  re-posting it as your own is not.
- **For a video call:** each speaker's own recording if it exists (Zoom, Riverside and StreamYard keep
  one per person). Without it, a full-frame vertical of one speaker is a 4.5x blow-up.
- **The brand's own clips:** 2 to 5 recent posts, or reels by the editor they want to match. Default:
  measure the brand's latest two.
- **Logo files and logo sound** for the end card. Default: rebuild the end card from the official logo
  files on the brand's measured timing, and say it is a rebuild.
- **Ask, with a default for "you decide":**
  - Where it plays: 9:16 for Shorts, Reels and TikTok (default); 16:9 or 1:1 on request.
  - Length: 35 to 45 s (default), 30 to 50 s range.
  - Captions: yes, word by word, in the brand's typeface (default).
  - Music: a light bed under the voice (default), or none.
  - Graphics: none until the storyboard shows a beat that needs one (default).
  - A paid placement? Then three hooks on one body.

## The shape

- **Length:** 30 to 50 s. The speaker's own voice and a light music bed.
- **0 to 3 s:** the hook, a line the speaker already says, even if it comes from later in the talk.
- **First appearance:** name and role, small, for 2 to 3 s.
- **The body:** one continuous stretch with pauses over about 0.32 s shortened to 0.22 s, not a
  supercut of picked sentences. One visual idea per beat. The speaker stays in frame; graphics come to
  them, with the speaker dimmed under each one (a dark tint at about 60%, a 3 px blur).
- **The payoff** (the joke, the twist, the number) is what the clip is built around. The music's drop
  lands on it.
- **The ending:** a sentence the speaker really finishes (the pitch falls, a real pause after), the
  mouth closed on screen for 1 s or more, then about 1.25 s of dim, blur and slow push-in while the last
  bar plays, the logo on the next downbeat, a fade to black.
- **Captions:** word by word as said, each line held about 0.2 s after its last word, the final line
  held about 0.5 s before the end card.
- **Delivery:** 1080x1920, 30 fps, BT.709, about 25 Mb/s, -14 LUFS, true peak under -1.5 dBTP.

## Steps

1. **Study** the whole source (`references/finding-the-clip.md`). Transcribe it with word times
   (`../video-core/scripts/words.py`), watch every camera and how the conversation ends. Write the story
   in two sentences, the payoff line and the best five lines. Measure the brand's own clips and
   ending (`../video-core/scripts/study.py`). Pick a stretch with a hook, a payoff and a finished
   sentence; check the finish with `../video-core/scripts/faces.swift --lips`.
2. **Storyboard, then wait for a yes.** Beat by beat: the seconds, the words, what fills the frame, the
   one move or graphic and its layer, the sound, a still per beat, the caption style, the ending. Show
   the raw source frame with the decision on the set (real set or cut-out, `references/cutout.md`).
   Every fact on a card carries its source. Send it inside the plan message from video-core, with
   every tool and cost.
3. **Cut the voice as an edit list** (`references/cutting.md`). Find the pauses with
   `../video-core/scripts/silences.py`, cut inside measured quiet, shorten long pauses, pad with room
   tone, never hold a frame. One JSON (`edit/edl.json`) drives the sound, the picture and the captions.
   Re-transcribe the edited voice and diff it word by word against the source.
4. **Clean and level the voice.** A studio lavalier: a 70 Hz high-pass, about 2.5:1 compression and a
   limiter. A hall's echo: `../video-core/scripts/isolate.swift` at 85% first, then re-transcribe.
5. **Make the picture.**
   - A multi-camera studio source: `scripts/reframe.py`, one locked 9:16 crop per camera shot.
   - A locked-off camera with a set to replace: the cut-out steps in `references/cutout.md`.
   - A call recording: check lip sync on the whole recording first (`references/footage-fixes.md`).
   - Soft footage: tell the user, with the cost and the wait, and upscale only on their yes.
6. **Graphics and captions** (`references/graphics-and-captions.md`). Graphics over the dimmed
   speaker, generated objects cut off their ground with `../video-core/scripts/objcut.swift`, keywords
   and captions word by word.
7. **Music.** Two or three takes, measured with `../video-core/scripts/beatgrid.py`, arranged by hand on
   the edit's clock so the drop lands on the payoff and the logo on a downbeat. No hit over a spoken
   word.
8. **Render and finish.** The picture muted at the best quality the engine allows, the sound from the
   same edit list with `../video-core/scripts/mix.py`, then `../video-core/scripts/master.py` to -14 LUFS.
9. **QC** (`references/qc.md`): `../video-core/scripts/clipqc.py` on the final and on the plate, the
   final's audio re-transcribed and diffed against the captions, a 2 fps contact sheet
   (`../video-core/scripts/filmsheet.py`), every join and the ending at full frame rate.
10. **Deliver** one final under one name. When someone else will judge the edit, add the
    before-and-after from `scripts/compare.py`. Show the user and wait; never post for them.

On every note, change only what the note is about. When several cuts built straight from "edit it"
keep missing, stop building: the plan was skipped. Go back to step 1.

## Keep and change

- **Keep:** the speaker's own words and voice; one continuous stretch over a supercut; full vertical in
  every frame (no 16:9 band with a title above and captions below: it reads as a repost); the speaker
  in frame under every graphic; captions word by word with no pop; an ending on a finished sentence;
  the frame-by-frame QC.
- **Change:** the typeface, colours and caption style (matched to the brand by measurement); the music;
  which graphics (cards for a technical talk, real footage for a story, 3D for one big moment); real
  set or cut-out; the end card.

## Checks

On top of the core finish checks in video-core:

- Every voice cut sits inside a measured quiet. The re-transcribed edit matches the source word for
  word.
- No held frame mid-clip. Held frames only under the end card.
- `clipqc.py` run on the final and on the plate, and every flag looked at.
- Caption words match the re-transcribed final, except the other person's words; every word starts
  within 0.12 s of its voice.
- No caption line ends in a full stop or comma; a repeated word shows once; no line talks to someone
  not in the clip ("like you said").
- No empty frame, no 16:9 band. A word behind the head stays about 90 px inside both edges.
- The ending: the mouth closed for 1 s or more, the logo on a downbeat, no hit over the last word.
- -14 LUFS integrated, true peak under -1.5 dBTP, 1080x1920, 30 fps, BT.709 tags.
- The file you checked is the new render: its modified time matches the clock and the log has no
  traceback anywhere.

## Known limits

- The free face, cut-out, object and voice-isolation tools use Apple Vision and Apple's audio units, so
  they need macOS. Off a Mac: pass `--faces` to `reframe.py` from another face tool, rembg for
  cut-outs, a paid isolator for echo.
- A call recording's small box cannot fill a vertical frame without a generative upscale, which costs
  money (about $0.08 a second) and time (about 50 to 80 minutes for a 100 to 160 s clip).
- A morph cut hides small jumps on one camera only; across a big change of pose it warps the face.
- The clean-plate key needs a locked-off camera and enough frames where the set shows.
- `reframe.py` finds camera cuts by frame difference with fixed thresholds; check `shots.json` with
  `--dry` on a new source.
- Music models ignore requested section lengths, so the bed is arranged by hand.
- Transcribers slip on small words and filler starts (80 to 110 ms late): check against the waveform.

## Learn more

- `references/finding-the-clip.md`: the bar, the study, the storyboard, finding the stretch, three
  hooks for an ad, picking and measuring the ending, rights.
- `references/cutting.md`: the edit list, voice cuts, fillers and morph cuts, cleaning the voice, a
  multi-camera source, full vertical, music and the end card, no hit on a word, render settings.
- `references/graphics-and-captions.md`: graphics over the speaker, picking graphics, inserts,
  captions, keywords, a word behind the head, colour.
- `references/cutout.md`: real set or cut-out, the free Mac pipeline, keying against the empty set.
- `references/footage-fixes.md`: call recordings, lip sync drift, asking before upscaling, a partial
  upscale blend, halftone for wide shots.
- `references/qc.md`: the numbers, the words, the eyes, layers measured alone, the before-and-after.
- `scripts/reframe.py`: a multi-camera 16:9 source as a 9:16 plate, one locked crop per camera shot,
  from the edit list.
- `scripts/compare.py`: the before-and-after, the original on the edit's clock beside the cut.
- Shared tools in `../video-core/scripts/`: `silences.py` (real pauses), `words.py` (word times),
  `faces.swift` (face boxes and lip opening), `cutout.swift` and `cutout.sh` (a person cut out),
  `objcut.swift` (an object off its ground), `isolate.swift` (echo removal), `halftone.py` and
  `dither.py` (soft footage as a style), `clipqc.py` (the numbers check), `study.py` and
  `filmsheet.py` (reference films and contact sheets), `beatgrid.py`, `mix.py`, `master.py` (sound).
