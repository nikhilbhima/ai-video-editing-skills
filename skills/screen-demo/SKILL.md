---
name: screen-demo
description: Use when someone wants a video of software really running on screen, such as an AI agent doing a job, a CLI or terminal workflow, a "how I do X now" before-and-after, or a proof-of-work explainer that walks a method step by step with a number and a cost on every step. Records the real run (headless or one window), retimes it honestly and cuts it like a film. Not for animated launch films with no real run in them (use product-film).
license: MIT
compatibility: Needs the video-core skill, ffmpeg and Python 3.10+ with numpy and Pillow. Node 22+ for Remotion. VHS (with ttyd) for headless terminal takes. macOS for one-window capture, typing for the user and the Vision OCR privacy pass; Linux and Windows notes inside.
metadata:
  kind: style
  engine: "ffmpeg, remotion"
  status: "ready"
  preview: "https://github.com/nikhilbhima/ai-video-editing-skills/releases/download/examples/screen-demo-agent.mp4"
  example: "https://github.com/nikhilbhima/ai-video-editing-skills/blob/main/examples/README.md#screen-demo"
  learned-from: "original; the proof-of-work look after honest tool walkthroughs (@gregisenberg) and Instagram business-reel type"
  author: "nikhilbhima"
---

# Screen demo

A short film of a real run of software: one prompt typed, the real run, the real result, cut so it
is watchable in under 30 seconds. The honest proof is watching it happen, so nothing is faked: the
waiting is sped up and labelled, the result plays at real speed, and every number comes from the
run. It is best for agents, CLIs and workflows. It is not for a product launch made of animated UI
(use `../product-film/SKILL.md`).

Paths in this skill are relative to this skill's folder.

## Before you start

Read `../video-core/SKILL.md` first. It holds the rules every style follows (ask before installing
or spending, true facts only, check every cut, never post for the user), the plan, the sound and
the finish. If `video-core` is not installed next to this skill, stop and tell the user to run:

```
npx skills add nikhilbhima/ai-video-editing-skills --skill video-core
```

The recording and retiming are plain ffmpeg and need no licence. The film around the take is built
in Remotion: free for individuals and companies of up to 3 people, a company licence beyond that.
HyperFrames (Apache-2.0) is the alternative engine; see `../video-core/SKILL.md`.

## Pick a look

| Look | What it is | Length | Read |
| --- | --- | --- | --- |
| Plain screen demo (default) | One real run in a terminal or app window: prompt, sped-up run, answer, results, honest totals. Variant: before and after from one link | 20 to 30 s | this file, `references/editing.md` |
| Proof-of-work explainer | One method on a real example, a slide per step with its tools, its number and its cost, a plain-prompt comparison, a bill and a summary tree | about 45 s | `looks/proof-of-work.md` |

Ask which one if the user does not say. "Show my agent doing X" is the plain demo. "Explain how I
did X" or "walk through my workflow" is the proof-of-work explainer.

## What you need from the user

- **The job,** in one sentence, and the exact prompt or command they would type. Default: write
  the prompt with them so the run is self-contained and never stops for a question ("don't ask me
  anything, just run it").
- **Where it runs:** a terminal agent or CLI (record headless with VHS) or a window app (record one
  window). Default: headless.
- **Their agent and model.** Record with the ones they really use, on their own account. Never
  swap the model for the camera.
- **What the result is used for,** so the payoff shows it there (the file in their editor, the
  rows in their sheet).
- **For before and after:** the one input both halves share (a link, a file) and the old way they
  used. Default: a made-up tool site with no real brand for the old way.
- **Private things that may show:** emails, names, keys, customer data. Default: assume yes and run
  the privacy pass.
- **Budget for the run itself.** A real agent run costs real tokens and API calls, and 3 to 6
  takes are normal. Give the cost per take in the plan.
- **Their voice for captions** (lowercase or not, a sample of how they write).

## The shape

### Plain screen demo, one run (about 24 s)

A starting plan; move the lines to fit the run.

| t | Beat |
| --- | --- |
| 0 to 1.5 s | The first caption over the terminal card: what the run will do, in the maker's words. Frame 0 is the thumbnail |
| 1.5 to 5 s | The prompt typed at 1x; the pasted part lands in one go with a key chip |
| 5 to 12 s | The run, sped up, a "sped up" tag on the whole time; the camera on the progress |
| 12 to 15 s | The answer at real speed, the camera on the sentence that matters |
| 15 to 20 s | Results card: the top rows of the real output, stand-ins where private |
| 20 to 24 s | End card: honest totals (how many, how long, what it cost) |

A 30-minute run fits the 7 s middle as a timelapse (`references/editing.md`).

### Plain screen demo, before and after from one link (about 27 s)

Heading card 1.2 s, the old way 7.7 s, heading card 0.9 s, copy the same link again 2.4 s, the
agent run 7.9 s, the result where it is used 4.6 s (3.7 s of its best shot), end card 2.2 s.
Each new place to read gets about 3 s. Full table and why: `references/editing.md`.

### Proof-of-work explainer (about 45 s)

Every slide two bars of the music (3.93 s at 122 BPM). See `looks/proof-of-work.md`.

## Steps

1. **Check the machine and interview the user** with `../video-core/SKILL.md`, plus the questions
   above. Run `node ../video-core/scripts/doctor.mjs`, and `command -v vhs ttyd` for VHS.
2. **Pick the look** and pitch it in a few lines: the prompt, where it runs, the shape with
   seconds, the payoff.
3. **Plan the take:** the throwaway folder outside the film's project, the two-line project note
   for the agent, the launch line with only the folder's own settings, the tape. List every tool
   and cost (the run per take, music if generated). Show the plan and wait for a yes.
4. **Check the setup:** `vhs assets/example.tape` from a scratch folder (about 7.6 s of a harmless
   `ls` and `ffmpeg -version`). For a window take, test the Screen Recording permission with a
   still first. See `references/recording.md`.
5. **Record 3 to 6 takes** of the real run (`references/recording.md`). Look at the first frame
   after `Show` on the first take for anything private. Keep the best whole take; never join two.
6. **Privacy pass** before anything is built from the take: OCR, the three matches, blur, recheck
   (`references/privacy.md`).
7. **Measure and retime:** find the seven times on the take, then
   `scripts/retime.sh <take.mp4> public/term.mp4 TYPE0 PASTE0 PASTE1 HOLD1 ENTER0 RUN0 ANS RUN_OUT TAIL`.
   Put the printed times in the film's clock file.
8. **Build the film** in Remotion: the terminal card, captions in the user's voice, a camera zoom
   per beat, the "sped up" tag from `RUN_START` to `RUN_END`, results card, end card
   (`references/editing.md`). For proof-of-work, follow `looks/proof-of-work.md` instead.
9. **Sound:** a calm bed lined up with the run start, soft key clicks, one click for the paste and
   one for Enter. `../video-core/scripts/mix.py` from the same clock, then `mixcheck.py`.
10. **Check** with the core finish checks and this skill's Checks. Show the user the cut, never a
    raw preview, and wait for their notes.
11. **Deliver:** render muted, `../video-core/scripts/master.py` with the mix, then
    `../video-core/scripts/deliver.py`. Suggest the post: one line on what it does, the film, and
    the tool's name and link in the reply.
12. **Clean up** after asking: delete the throwaway folder; keep the raw unblurred take out of
    anything shared.

## Keep and change

- **Keep:** the real run, uncut where it matters (the result) and labelled where sped up; the
  answer at 1x; numbers from the run's own files; a clean agent with no add-ons on screen; one
  clock file for picture and sound; the tool named on an end card or in the reply, never as an ad.
- **Change:** the job and prompt, the agent and model (always the user's), the captions' voice, the
  card colours and font, the music, the look.

## Checks

On top of the core finish checks in `../video-core/SKILL.md`:

- The "sped up" tag is on screen for the whole sped-up stretch and only then. The answer and
  every result play at 1x.
- No run clock on screen that contradicts the post or the end card.
- Every number on screen matches the run's output files or the provider's billing records.
- The pasted part appears in one frame, with no grey suggestion text before the first typed
  character.
- OCR on frames of the delivered file finds no email, key, user name or machine name, and a
  contact sheet checked by eye agrees (`references/privacy.md`).
- Each new place the viewer has to read holds about 3 s; a payoff clip runs 3 to 4 s and ends
  before a shot change.
- Frame 0 is whole and works as the thumbnail.
- `../video-core/scripts/motionqa.py` on the delivered file: no still stretch outside the planned
  holds (an idle agent sped up can still look frozen).
- `../video-core/scripts/clipqc.py`: specs and loudness, -14 LUFS, true peak under -1.5 dBTP.

## Known limits

- Typing for the user and one-window capture are macOS only here. On Linux and Windows the user
  types and OBS or ffmpeg records.
- VHS records terminals only, and always writes 25 fps whatever the tape says.
- Agents answer differently take to take; a run cannot be repeated exactly. Plan several takes and
  budget for them.
- The headless page screenshot works only for public pages with no login.
- OCR misses small, fast or covered text and misreads "@". The eye check stays.
- The OCR, blur and timelapse steps are snippets in the references, not scripts yet.

## Learn more

- `references/recording.md`: headless VHS takes, a clean agent launch and its project note,
  measuring a take, one-window capture, typing for the user, a real web page without screen
  recording, other systems.
- `references/editing.md`: retiming, speed honesty, timelapses, the edit file, the frame and
  camera, results and end cards, before and after from one link, heading cards, sound, finish.
- `references/privacy.md`: what to set up before a take, finding private values (OCR and three
  matches), blurring, stand-ins, keeping the raw take private.
- `looks/proof-of-work.md`: the proof-of-work explainer look, its shape, template, sound and facts.
- `scripts/retime.sh`: a raw take to the film's terminal clip in one ffmpeg call (typing, paste,
  Enter, sped-up run, answer), with the times printed.
- `assets/example.tape`: a harmless VHS tape to check the setup and to copy for a real take.
- VHS by Charm: https://github.com/charmbracelet/vhs (MIT).
