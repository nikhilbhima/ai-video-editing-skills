---
name: video-core
description: Use first for any video an agent makes, such as a launch film, product or feature video, talk clip, explainer, event recap, match cut or screen demo. Holds the rules, the flow (machine check, interview, pitch, a plan with every tool and cost, make, check, deliver), music, voice and the mix, the finish, tool and licence guides, and every shared script. Not a style on its own; it routes to the style skills.
license: MIT
compatibility: Needs Node 22+, Python 3.10+ with numpy and Pillow, and ffmpeg. Remotion renders on macOS 15+, Linux (glibc 2.35+) or Windows x64. The Swift tools need macOS with the Xcode command line tools. Paid music, voice and generated images need the user's own API keys and network access.
metadata:
  kind: "core"
  engine: "remotion, hyperframes, python"
  status: "draft"
  preview: ""
  example: ""
  learned-from: "original; public sources are credited in each reference"
  author: "nikhilbhima"
---

# Video core

These skills let a coding agent make finished short films: launch films, product and feature videos,
clips cut from talks, explainers, recaps and demos. The agent is the director, the editor and the
sound editor. The picture is written as code (Remotion, HyperFrames, or Python and ffmpeg), the sound
is generated or chosen and then measured, and every cut is checked the way a viewer would see it
before the user sees it. This skill holds what every style shares: the rules, the flow, sound,
the finish, the tools and the scripts. Each style skill adds its own shape and steps.

`CORE` in commands means this skill's folder (the one holding this file). Read this page, then only
the references the job needs.

## Rules that never bend

1. **Ask before you install, spend money or sign in.** Show the plan first and wait for a yes. Paid
   calls the user approved in the plan can run; anything new needs a new yes. A key on the machine
   is not permission to spend from it. Write every install and download into `installs.json` in the
   film folder (what, where, size, how to remove it) so the user can keep or delete them at the end.
2. **Every fact on screen is true and has a source** (their site, their docs, their numbers). Never
   invent stats, quotes, customers, logos or features. A title that says "every" or "all" must be
   literally true.
3. **Show the real product.** Rebuild its UI from its real screens, CSS and site, piece by piece, and
   ask the maker for the real screens first: a close copy reads "vibe coded" to the person who built
   it. AI image and video models never draw UI, text or logos: they garble them. With no UI yet, say
   so in the plan, build a plain stand-in or make the film typographic, and invent no features. A
   brand film about a value (durability, care) needs no UI: its hero is one visual idea.
4. **Hook fast.** The first big moment lands by 10 to 14 s, or about a third of the way in for films
   under 30 s. Text lands faster than a voice would say it, then holds at least 1.5 s. No empty or
   black frames between beats. The first frame already shows something worth stopping for (X uses it
   as the thumbnail).
5. **Check every cut yourself** with stills, contact sheets, the motion check and audio
   measurements, then fix, then show. Never show raw or half-built previews.
6. **You cannot hear.** Measure audio (tempo, hits, loudness, what is buried). Give the user two or
   three music takes to pick by ear, with one measured line each.
7. **Never post, publish or push for the user, and never print an API key.** Keys live in the
   environment; ask the user to set them, never to paste them into the chat.
8. **Only use sound, voices, footage and fonts the user may publish commercially** (`references/licenses.md`).

## The flow

1. **Check the machine.** `node $CORE/scripts/doctor.mjs`. Read-only: what is missing (with the
   install command for this OS), whether Remotion and HyperFrames can render here, the 3D tier, the
   Apple tools, which API keys are set.
2. **Interview.** One short message, numbered questions, a default for each; "you decide" is a fine
   answer (`references/interview.md`). Read their site and code first and pre-fill.
3. **Research, if they agree.** Study one to three films they love and the product itself
   (`references/research.md`).
4. **Pitch.** Pick the style (below), then pitch two or three ideas in it, one sentence each. **Wait
   for a pick.** A well-made film on a weak idea wastes the whole build (`references/craft.md`).
5. **Plan.** One message: the idea in a line; the beats with the second each starts; the look; every
   tool for each job marked free or paid with its cost; what gets installed, with sizes; what needs a
   key or sign-in; the total cost and time; one question. **Wait for a yes**
   (`references/workflow.md`, The plan message).
6. **Make.** Set up only what was approved (`references/setup.md`). Write DIRECTION.md (every beat,
   its time, its sound, the source of every fact). Then **music first**: takes, measured, picked by
   the user, re-cut so its hits land on the story. **Then voice**: takes, measured, word timings.
   **Then the picture, cut to the music**, scene by scene, checking stills as you go.
7. **Check** like a viewer (`references/finish.md`): contact sheets, the motion check, the numbers
   check, phone size, loudness, every fact against its source.
8. **Deliver** the files, name the pick, say in two or three lines what changed.
9. **Notes and the next cut** (`references/notes.md`): turn each note into a fix with a time, a
   place and a number; change only what the note is about. When they are done, clean up from
   `installs.json` on their say.

## Pick a style

Match the job to one style skill, then follow its steps. Each links back here for the rules, the
sound and the finish.

- **talk-clips**: a short vertical clip cut from a podcast, talk, interview or video call.
- **paper-collage**: a paper cut-out collage explainer built from archive photos (the Vox look).
- **product-film**: a motion-graphics film for a product, app or feature launch (product launch,
  hype trailer, quote film, feature reel, site loop, B2B product animation, starter pack).
- **match-cut**: one shape carried through many worlds, cut on the beat.
- **screen-demo**: a real run of software filmed on screen (an agent, a CLI, a workflow), including
  the proof-of-work explainer.
- **event-recap**: a recap film from an event's photos and phone clips.
- **video-references**: not a style; save reference films and read them back to study them before
  a pitch.

If the matching skill is not installed next to this one, tell the user to run:

```
npx skills add nikhilbhima/ai-video-editing-skills --skill <name>
```

## The shared ending

Every style ends the same way:

1. **One clock file** (`src/data/timeline.json`) holds every time; the picture and the mix both read
   it, so they never drift.
2. **The mix:** `python3 $CORE/scripts/mix.py src/data/timeline.json public/audio/mix.wav`, then
   `mixcheck.py` for effects buried under the music or lost on a phone.
3. **Render the picture muted** (an audio track encoded inside the render lands about 43 ms late).
4. **Master:** `python3 $CORE/scripts/master.py out/film.mp4 out/film-master.mp4 --audio public/audio/mix.wav`
   puts the mix on at -14 LUFS, true peak under -1.5 dBTP, by one fixed gain.
5. **The viewer's check:** `filmsheet.py` at 2 fps, `motionqa.py` with the planned holds and moves,
   `clipqc.py`, phone-size stills, every fact checked (`references/finish.md`).
6. **Deliver:** `python3 $CORE/scripts/deliver.py out/film-master.mp4 out/deliver --name <film>`
   writes the X file, the site loop, a muted loop and a poster, converted to TV range.
7. **Commit each cut in the film's own git** ("cut 3: tighter intro"), so any cut can be rebuilt.

## Scripts

All in `scripts/`. Run each with `--help` first. Python ones need numpy and ffmpeg on PATH; Swift
ones need macOS.

- `doctor.mjs`: the read-only machine check (`--json` for data).
- `beatgrid.py`: exact tempo, first beat and downbeat of a track.
- `onsets.py`: exact times of the hits in a stretch of a track (`--low` for drops).
- `shape.py`: loudness over time and the likely drops of a music take.
- `keyfind.py`: key, low-end share and brightness of a track or a stretch of it.
- `recut.py`: re-cut a music take so its drop and hits land where the story needs them.
- `music.py`: music takes from an ElevenLabs composition plan, validated before any request.
- `tts.py`: voice takes from Breeze (free, local, Apple silicon, any voice described in words), Kokoro
  (free, local, any machine), Mistral or ElevenLabs.
- `takes.py`: measure voice takes (length, pitch, spread, pauses) to pick the best.
- `words.py`: word timings from whisper.cpp (free), Mistral Voxtral or ElevenLabs.
- `voicedata.py`: onset, per-frame level and words of each take, as one JSON for the picture.
- `bands.py`: per-frame frequency bands of a voice, for visuals that move with it.
- `silences.py`: the real pauses in speech, so voice cuts never clip a word.
- `sfxgen.py`: a free kit of 15 synthesized sound effects.
- `sfxinfo.py`: onset and peak of every sound effect, for placing them.
- `mix.py`: the whole mix from the timeline JSON (layers, one shared room, dips under hits).
- `mixcheck.py`: which effects are buried under the music or silent on a phone.
- `master.py`: the mix onto the muted picture at -14 LUFS by one fixed gain.
- `sheet.py`: a labelled contact sheet of a folder of stills.
- `filmsheet.py`: contact sheet, cuts and loudness of a finished video or a reference.
- `motionqa.py`: the motion check (still stretches, planned moves that show nothing, loop seams).
- `clipqc.py`: the numbers check (specs, loudness, freezes, black, odd frames, dead air).
- `deliver.py`: the X file, the site loop, the muted loop and the poster.
- `study.py`: download and dissect a reference film (cuts, loudness, contact sheet).
- `xpost.py`: read a public X post or profile, free, no login.
- `museum.py`: CC0 and public-domain pictures from four open collections, with licence and date.
- `archive.py`: openly licensed footage, pictures and sounds from the Internet Archive and Openverse.
- `photofilm.py`: a small Python engine for films made from photos and phone clips.
- `align_stills.py`: line chained generated stills back up so a locked camera never jumps.
- `align_clip.py`: drop a first and last frame clip into aligned stills, lined up and colour-matched.
- `dither.py`: two-colour dithered footage or stills (the halftone "edit" look).
- `halftone.py`: a cut-out person as dots in brand colours, for soft footage.
- `cutout.swift` and `cutout.sh`: a person cut out of footage (Apple Vision) as transparent ProRes.
- `objcut.swift`: the main object of a still off its ground (Apple Vision), as an RGBA PNG.
- `faces.swift`: face boxes per frame, and with `--lips` how open the mouth is.
- `eyes.swift`: how open each eye is on every face, to catch closed eyes.
- `isolate.swift`: Apple's Voice Isolation offline, to take a hall's echo out of a talk.
- `upscale.swift`: Apple's video super resolution, 4x, free and local (macOS 26+).

Recorded CC0 sounds to layer over the kit: `assets/sounds/kenney/` (25 files, README and licences).

## Learn more

- `references/interview.md`: the questions to ask, the defaults, and what to find out yourself.
- `references/workflow.md`: the flow in detail, the plan message, DIRECTION.md, the one clock, commands.
- `references/craft.md`: the idea, pacing numbers, story shapes, the look, what reads as slop.
- `references/hooks.md`: hooks and retention for short videos: the first line, the first frame, sound, the payoff.
- `references/directing.md`: briefs as numbers, motion numbers, follow-ups, long runs, a review jury.
- `references/moves.md`: named edit moves (box-flash captions, pixel portals, grid reveals) in code.
- `references/sound.md`: music, voice, effects, the mix and mastering, with prompt libraries.
- `references/finish.md`: checking every cut, then delivering it.
- `references/notes.md`: what the user's notes usually mean, and how to act on them.
- `references/research.md`: studying reference films, what works in a niche now, reading X posts, found pictures, the product.
- `references/sources.md`: where to find footage, images, music and sound effects you may use, and how to search your own footage by words.
- `references/tools.md`: every tool by job, free option first, Apple built-ins on a Mac, with costs.
- `references/licenses.md`: what can go in a published film (engines, code, sound, voices, images).
- `references/setup.md`: installs, keys, the film folder, small machines, sandboxes.
- `references/engines.md`: Remotion (default) and HyperFrames, product UI, rendering, gotchas.
- `references/blender.md`: one photoreal hero object as 4K plates on a laptop.
- `references/generated-footage.md`: generated worlds around one exact hero, timelapse from stills.
