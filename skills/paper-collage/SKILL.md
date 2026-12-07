---
name: paper-collage
description: Use when someone wants a Vox-style paper collage explainer, a "paper cut-out" or "collage animation" video about a history, a place, an invention or an idea. Makes it from a topic and real public-domain pictures cut out on paper, with torn edges, layered shadows, map and chart cards, stop-motion jitter and paper sounds. Also the fast treated-image manifesto film. Not for product demos (product-film) or cutting talks (talk-clips).
license: MIT
compatibility: Needs the video-core skill, Node 22+ for Remotion (or HyperFrames), ffmpeg, and Python 3.10+ with numpy and Pillow. Cut-outs use Apple Vision on macOS 14+ with the Xcode command line tools, or rembg on any system.
metadata:
  kind: style
  engine: remotion
  status: draft
  preview: ""
  example: ""
  learned-from: "Vox-style collage reels by @prakhardoesai, @eightsenses.media, @josephswork, @motii_nv and @naughtyyjuan; the open skills heygen-com/hyperframes-community-skills vox-explainer (Apache-2.0), prakhar2603/vox-collage-skill and xikhar/papercraft (MIT)"
  author: "nikhilbhima"
---

# Paper collage

A documentary explainer made of paper: real archive photographs cut out with a paper margin, torn
strips with typed labels, a map card and a chart card on a paper ground, moving in stop-motion steps
under a smooth camera, with soft paper sounds under a voice. Best for a history, a place, an
invention or a "why is it like this" question, 45 to 90 s in 16:9 with a 30 to 45 s vertical cut
from the same timeline. Not for showing software (product-film, screen-demo) or a talking head
(talk-clips). A fast variant, one spoken belief over a storm of treated images, is in
`references/manifesto.md`.

## Before you start

Read `../video-core/SKILL.md` first. It holds the rules every style follows (ask before installing
or spending, true facts only, check every cut, never post for the user), the plan, the sound and
the finish. If `video-core` is not installed next to this skill, stop and tell the user to run:

```
npx skills add nikhilbhima/ai-video-editing-skills --skill video-core
```

**Engine.** Remotion is the default here: the two clocks, the parallax layers and a shadow per
piece are plain React (`references/motion.md` has the code). Remotion is free for individuals and
companies of up to 3 people; a bigger company needs a Remotion company licence. HyperFrames
(Apache-2.0) is the alternative and has ready paper blocks (`torn-paper-rip`,
`paper-collage-reveal`, `stop-motion-cadence`). Both are in `../video-core/references/engines.md`.

Paths below are relative to this skill's folder (`scripts/paper.py`,
`../video-core/scripts/museum.py`). From a film's folder, put the installed skills' path in front.

## What you need from the user

One message, a default for each question (`../video-core/references/interview.md`):

- **The topic and the one question the film answers.** Default: you offer two or three questions
  and they pick one ("How did the bicycle change the way cities were built?").
- **Length and frame.** Default: 60 s in 16:9, plus a 30 to 45 s 9:16 cut from the same scenes.
- **Voice.** Their own recording, a voice they may publish, or text to speech
  (`../video-core/references/sound.md`). Default: text to speech from the approved script, after
  they hear one line. With no voice, the lines go on strips and the film runs about 20% longer.
- **Look.** Archive paper (default), white editorial or dark newsprint (`references/look.md`). They
  see one still in that look before anything is built.
- **What they already have.** Photos, scans, a brand colour, a font, a book the facts come from.
- **Facts.** Default: you research, and every date, number and name goes into SOURCES.md with its
  source for them to check.

## The shape

A 60 s explainer in 16:9 (scale the times for 45 to 90 s):

| Time | Beat | On screen |
| --- | --- | --- |
| 0 to 4 s | Hook | Frame 1 is already a collage. One archive photo, the camera pushing in; the question on a torn strip by 2.5 s |
| 4 to 12 s | What we know | Today's version of the thing: 3 or 4 pieces landing one per phrase, 1.5 to 2 s apart |
| 12 to 18 s | The turn | A year stamped on in big serif; a person or object rises from behind a strip; a tag names them |
| 18 to 34 s | The story | 3 or 4 scenes of 4 to 5 s, each a different layout: a pile of evidence, a push into a photo, a newspaper layer, a map card |
| 34 to 46 s | The proof | The one thing the viewer can check: a route on a map card, or a chart card with before and after at the same scale |
| 46 to 54 s | The payoff | The answer in one line, on the accent: a highlighted strip or inside a paper circle |
| 54 to 60 s | The close | Back to the opening photo, now understood. The last line, the pieces settle, a 1 s hold |

Numbers that hold at every length:

- A scene lasts 4 to 8 s. Inside it an authored event (a landing, a label, a mark, a camera move) comes
  every 1.5 to 2.5 s, and never more than 3 s apart.
- The question is on screen by 3 s, the turn lands by 30% of the length, the payoff by 80%.
- No two scenes in a row share a layout. Side-by-side cards are at most a third of the scenes; more
  reads as a slideshow.
- At most four kinds of transition a film, with the torn rip as the signature
  (`references/motion.md`).
- One promoted line on screen per act; everything else is labels of one to three words.
- The 9:16 cut: hook, the turn by 6 s, 3 or 4 scenes of 4 to 6 s, payoff, close, inside the safe
  zones (`references/look.md`).

**A worked example: "How the bicycle changed cities"** (60 s, archive paper). It opens on a busy
period street photo, pushing in, with the question typed on a torn strip. The camera pushes into one
rider; the street drops away and the rider, now a cut-out with a paper margin, lands on the cream
ground. A year stamps on behind them, and an engraved advert for an early safety bicycle slides in
with a source tag. A map card of one city: a red route draws along the streets the source names,
pins dropping with soft taps. A chart card: riders counted on one street in two years, red paper
bars growing in steps. The payoff lands on a highlighted strip, and the close returns to the
opening street with the rider back in it. Every year, street and count comes from SOURCES.md; the
example names none because none has been checked.

## Steps

1. **Flow.** Run the core flow (`../video-core/references/workflow.md`): the machine check, the
   questions above, then pitch two or three angles on the topic in one sentence each. Wait for a pick.
2. **Script and beat map.** Write the voice lines, and for each beat: its layout, its moves (an
   entrance, the camera, the transition, from `references/motion.md`), the picture it needs and the
   source of its fact. Start SOURCES.md (`references/sourcing.md`). Send the plan message with every
   tool and cost. Wait for a yes.
3. **Pictures.** `python3 -I ../video-core/scripts/museum.py search ...`, then `sheet` to see them
   (`references/sourcing.md`, A search plan). Show the sheet with your picks marked, then `fetch`
   only the picks. Log each one's licence in SOURCES.md as you go.
4. **Cut-outs and pieces.** `swift ../video-core/scripts/objcut.swift in.jpg cut/in.png` on a Mac,
   rembg elsewhere. Check each over mid grey. Then `scripts/paper.py cut`, `strip` and `ground`
   (`references/sourcing.md`, Making the pieces).
5. **Style frames.** Build one still per beat in the engine, full size, with pieces, type and
   shadows but no motion. Make a contact sheet with `../video-core/scripts/sheet.py` and check each
   frame against `references/look.md`, Composition. Show the sheet. Wait for a yes: a change here
   costs a tenth of a change after the build.
6. **Voice.** Record or generate it, then word times with `../video-core/scripts/words.py`. The voice
   is the clock: every landing, label and cut is keyed to a word time.
7. **Build.** One composition, one sequence per beat, the helpers in `references/motion.md`
   (`stepped`, `boil`, `Piece`, `Layer`). One `boil` switch for the whole film. The 16:9 and 9:16
   versions are two compositions sharing the scenes.
8. **Sound.** Paper sounds by `references/sound.md`, a music bed, all placed by
   `../video-core/scripts/mix.py` from the same timeline as the picture.
9. **Check** (below, then the core finish in `../video-core/references/finish.md`). Show the user the
   cut with the numbers.
10. **Deliver** both frames, SOURCES.md, and the post text with a credit line for every CC BY
    picture. The user posts it.

## Keep and change

- **Keep:** real photographs only; a paper margin and one light from the top left; elements on a
  12-a-second step under a smooth camera; an event every 1.5 to 2.5 s; the torn rip; one accent
  colour; quiet, dull paper sounds; a source for every fact.
- **Change:** the topic, the look (three grounds), the accent colour, the fonts within their three
  jobs, the voice, the music, the length and the frame.

## Checks

On top of the core finish checks:

- **Rights.** Every picture and sound has a SOURCES.md row with a licence from the allowed rows in
  `references/sourcing.md`. No NC or ND, no CC BY-SA in a paid film, every CC BY credit in the post
  text.
- **Facts.** Every date, number and name the voice says has a source row.
- **Frames.** On the contact sheet, every frame passes `references/look.md`, Composition: two
  elements in relation, pieces overlapping, labels on their subjects, nothing in the 9:16 button
  zones. Crop every hand circle and arrow from a rendered frame: it sits on its feature.
- **One light.** Every shadow falls down and to the right, in a warm dark, never grey.
- **Steps.** Step through one landing frame by frame with the camera still: the piece changes pose
  only on the 12-a-second grid (every 2nd frame at 24 fps).
- **Dead time.** Render a check copy with `boil` off and run
  `python3 -I ../video-core/scripts/motionqa.py out/check.mp4 --still 3 --holds <planned holds>`:
  no unplanned still stretch of 3 s or more. With the boil on, every frame moves and the check
  cannot see a dead hold.
- **Event gaps.** From the timeline's list of events, no gap over 3 s inside a beat.
- **Push-through seams.** Across each cut out of a photo, the subject's centre moves under 30 px and
  its size changes under 10%, measured on the two frames.
- **Sound.** Paper sits 12 to 18 dB under the voice, no more than about four paper sounds a second,
  `../video-core/scripts/mixcheck.py` passes, and someone has listened on a phone speaker.

## Known limits

- `paper.py` makes stills. A held piece boils as a whole (a small seeded jitter); its torn edge does
  not re-draw per pose. Drawn marks that boil line by line need SVG (HyperFrames `hw-boil`).
- Apple Vision keeps enclosed holes full and can drop thin parts; old low-contrast photos matte
  badly. The fallbacks are a hand mask or the whole photo as a torn print.
- `museum.py` does not search the Library of Congress, the Internet Archive or national archives;
  those are searched by hand.
- No Remotion starter project for this style ships yet: build from the snippets in
  `references/motion.md`, or from the HyperFrames blocks.
- No recorded paper sounds ship in this repo: use the Kenney taps and sfxgen in video-core, the
  papercraft synth, CC0 recordings, or the user's own two-minute recording.
- Many large pieces with CSS shadows slow a browser render; bake shadows for pieces that never move.

## Learn more

- `references/look.md`: the three looks with colours, paper and grain, cut-out margins and edges,
  shadow numbers, type, labels, map and chart cards, the five layers of a frame, 9:16 safe zones.
- `references/motion.md`: the two clocks, boil, entrances with durations, camera and parallax,
  transitions, timing rules, and Remotion and HyperFrames code.
- `references/sourcing.md`: where public-domain pictures come from, rights file by file,
  SOURCES.md, cutting out on any system, and `paper.py` usage.
- `references/sound.md`: which paper sound goes with which gesture, where to get it free, levels.
- `references/manifesto.md`: the fast variant, one spoken belief over treated images.
- `scripts/paper.py`: cut-outs on a paper margin with clean, cut or torn edges, torn strips, paper
  grounds (numpy and Pillow, seeded).

Learned from public work: the HyperFrames community skill `vox-explainer`
(github.com/heygen-com/hyperframes-community-skills, Apache-2.0) for the two clocks, the push-through
seam numbers, the circle reveal, the event gap and the frame rules; @prakhardoesai's
`vox-collage-skill` (github.com/prakhar2603/vox-collage-skill, MIT) for archive photos cut out and
risen from behind torn paper, and credits in the post; @xikhar's papercraft
(github.com/xikhar/papercraft, MIT) for paper sound levels and tinted shadows; reels by
@eightsenses.media (one timeline for both frames, maps, charts, newspapers), @josephswork (the five
layers), @motii_nv (a subject breaking out of its frame), @prathm_edition (parallax layers and a
vehicle's bob) and @naughtyyjuan (a whole street built from cut-outs). Ideas and numbers only; no
code was copied.
