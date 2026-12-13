# Workflow: from the first message to the next cut

The flow every style follows, the plan message, the DIRECTION.md template, the one clock and the
commands for one full pass. In commands, `CORE` is the folder of the installed video-core skill
(the folder holding its SKILL.md): set it once, `CORE=/path/to/skills/video-core`.

## Contents

- The flow
- Pitching the idea
- The plan message
- DIRECTION.md template
- One clock
- Order of work
- Commands for one full pass
- Cleaning up
- Common mistakes in every job

## The flow

1. **Check the machine.** `node $CORE/scripts/doctor.mjs`. It installs nothing. Read what is
   missing, whether Remotion and HyperFrames can render here, the 3D tier, which API keys are set.
2. **Interview** (`interview.md`), one short message with a default for each question.
3. **Research, if they agree** (`research.md`): study one to three films they love, read the
   product's site and code for the real UI, colours, fonts and facts.
4. **Pick the style and pitch.** Match the job to a style skill (SKILL.md, Pick a style), then
   pitch two or three ideas in that style, one sentence each, and wait for a pick.
5. **Plan and permission.** Send the plan message (below). Wait for a yes.
6. **Set up** only what was approved (`setup.md`): a folder for the film, its own `git init`,
   installs recorded in `installs.json`.
7. **Story.** Write DIRECTION.md: every beat with its second, what is on screen, the sound, and
   the source of every fact. Story shapes are in `craft.md`.
8. **Music first, then voice** (`sound.md`). Generate takes, measure them, let the user pick by
   ear, re-cut the pick so its hits land on the story. Every time goes in one clock file.
9. **Picture**, cut to the music, scene by scene (`engines.md`, and the style skill's steps).
10. **Check like a viewer** (`finish.md`): stills, contact sheets, the motion check, the numbers
    check, phone size, loudness.
11. **Mix, master, deliver.** `mix.py`, render the picture muted, `master.py` to -14 LUFS,
    `deliver.py`. Show the cut, take notes (`notes.md`), make the next cut. Commit every cut in
    the film's own git.
12. **Clean up** when they are done (below).

## Pitching the idea

A well-made film on a weak idea wastes the whole build (`craft.md`, The idea). Pitch two or three
ideas, one sentence each, in the shape of a reference's idea, not its look. Each pitch says how it
would be made (2D, stills, footage, generated) and anything that costs money. Then wait.

When the look is the open question, show it instead of describing it: one 2 s beat of the subject
rendered in three or four looks, side by side or one after another with the names listed. A look
picked from frames beats one picked from adjectives.

## The plan message

Plain text, in this order, short:

1. The idea they picked, in one line ("A 30 s hype trailer: a voice memo turns into a to-do list
   on the drop").
2. The beats, one line each with the second it starts.
3. The look: background, type, accent colour, how the product or subject appears.
4. The tools for each job (picture, music, effects, voice, word timing, anything else), each
   marked free or paid with its cost (`tools.md`).
5. What gets installed, with sizes, and what needs a sign-in or a key.
6. The total cost and the time estimate. If the engine is Remotion and the user's company has more
   than 3 people, say they need a Remotion company licence, or offer HyperFrames (`engines.md`).
7. One question. Everything free: "Can I go ahead with these free tools?" Anything paid or signed
   in, name it in the question: "Can I go ahead? The only paid part is generated music, about
   $0.60."

## DIRECTION.md template

Write this before any picture code. Times in seconds. Every fact gets a source.

```markdown
# <Film name>

For: <where it plays>. Length: <s>. Music: <take>, <BPM>, drop at <s>.
Look: <stage, type, accent, how the product appears>.

## Beats

| t | Picture | Sound | Words on screen |
|---|---|---|---|
| 0.0 | A point of light on black | First drum hit | |
| 0.6 | The line opens with the voice | Voice: "..." | "..." word by word |
| 7.8 | A blade slices the line | Big hit + slice effect | |
| 8.0 | DROP: the name lands | Drop | "<Name>" |

## Facts on screen and their sources

- "56 languages": <url or file>, checked <date>.

## Build notes

- What each scene's file is, what is measured and what is hand-placed.
```

## One clock

Every time in the film lives in one file: `src/data/timeline.json` (or a module that reads it).
The picture reads it; `mix.py` reads the same file for the sound. Re-timing the film means
editing numbers in one file, then re-rendering and re-mixing. The agent never types a time into
a scene: it reads it from the clock.

Measured values go in the clock, never guesses: the BPM and first beat from `beatgrid.py`, hit
times from `onsets.py`, voice onsets and word times from `voicedata.py`.

To add a section after the film is cut, add it in whole bars and shift every later time by that
many bars in one pass over the clock, so the music, the hits and the picture stay in sync; then
re-run the effects list and the mix.

## Order of work

1. DIRECTION.md; show the beats first if the user asked to see them.
2. Music takes, measured; the user picks; re-cut so the drop lands on the planned second.
3. Voice takes (if any), measured; pick the cleanest; word timings.
4. The clock file from 2 and 3.
5. The effects list from the beats: generate, then `sfxinfo.py` for onsets and peaks.
6. Picture, scene by scene, checking stills of each scene as you go.
7. Mix, render muted, master, check the whole file (`finish.md`).
8. Deliver and show. Then notes, and the next cut.

## Commands for one full pass

Render the picture muted and add the mix in `master.py`: an audio track encoded inside the render
gets about 43 ms of encoder delay at its start, which makes every hit land late.

```bash
# music
python3 $CORE/scripts/beatgrid.py audio/music/A1.mp3 100 160
python3 $CORE/scripts/shape.py audio/music/A1.mp3
python3 $CORE/scripts/onsets.py audio/music/A1.mp3 6 10 8
python3 $CORE/scripts/recut.py audio/music/A1.mp3 audio/music/pieces.json audio/music/score.wav

# voice
python3 $CORE/scripts/tts.py breeze refs/lines.txt audio/voice      # Apple silicon; kokoro elsewhere
python3 $CORE/scripts/takes.py audio/voice
python3 $CORE/scripts/words.py audio/voice/hook.wav
python3 $CORE/scripts/voicedata.py audio/voice/*.wav --fps 30 --out src/data/voice.json

# effects (the free kit, or generated ones)
python3 $CORE/scripts/sfxgen.py audio/sfx
python3 $CORE/scripts/sfxinfo.py audio/sfx --out src/data/sfx.json

# mix, render, master, check, deliver
python3 $CORE/scripts/mix.py src/data/timeline.json public/audio/mix.wav
python3 $CORE/scripts/mixcheck.py src/data/timeline.json
npx remotion render src/index.ts Film out/film.mp4 --muted --concurrency=4 --crf=14
python3 $CORE/scripts/master.py out/film.mp4 out/film-master.mp4 --audio public/audio/mix.wav
python3 $CORE/scripts/filmsheet.py out/film-master.mp4 out/check.jpg --fps 2
python3 $CORE/scripts/motionqa.py out/film-master.mp4 --holds 12.5-14 --moves 3.0,6.2
python3 $CORE/scripts/deliver.py out/film-master.mp4 out/deliver --name my-film
```

For HyperFrames, the render line is `npx hyperframes render --fps 30 --quality high --output
out/film.mp4` with the composition's audio left out (`engines.md`). Engine-free styles render with
their own Python script.

## Cleaning up

When the user says they are done:

1. Delete without asking: render bundles in the temp folder made since this film started
   (Remotion leaves `remotion-webpack-bundle-*` folders, about 35 MB each), test stills, and
   contact sheets outside `out/deliver/`.
2. Read `installs.json`. Show each item with its size in one short list and ask: "Want me to
   delete these, or keep them for your next film?" Suggest keeping shared tools (ffmpeg, Node,
   models) if they will make another film; suggest deleting film-only bulk (`node_modules`, a
   venv, renders of old cuts).
3. Delete only what they chose, with the `remove` command recorded for each item. Never remove
   anything that was on the machine before this film.
4. Keep `out/deliver/`, DIRECTION.md, the source and the git history: that is the film.
5. Say how much space came back (`du -sh` before and after).

## Common mistakes in every job

- Trusting timestamps in a music prompt. Models ignore them: generate, measure, then re-cut.
- Writing a hush into a music prompt. Six of six takes ignored it: make the hush in the mix.
- Music too loud under the voice. Duck it about 10 dB under speech.
- Effects nobody can hear. Run `mixcheck.py`: buried under the music, or all bass and silent on a
  phone.
- Two music takes that differ only in the drums. The user hears one track twice: change the
  melody, the instruments, the tempo or the key.
- Two files delivered with no word on which is the pick. Name one as the final.
- A new effect in every beat to make an edit look "premium". One visual idea per beat, chosen in
  the approved plan.
- Rendering inside a sandbox that blocks Chrome (some agent sandboxes on macOS do). Hand the
  render command to the user to run in their own terminal.
- Two heavy renders at once on an 8 GB machine.
- Trusting a contact sheet for motion. Stills pass a frozen film: run `motionqa.py` on every cut.
- Adjectives in a brief or a note ("premium", "bouncy", "make it better"). Write the number, the
  time and the place (`directing.md`).
- Typing a cut's time into an effect ("until 3.3 s") or comparing times rounded to 1 ms: the
  frame on the cut lands on the wrong side and flashes. Tie effects to the shot or scene, or to
  frame numbers.
- Copying a reference's look but not its idea. A polished explainer with a caption on every beat
  misses a reference that was one object, one twist and one line.
