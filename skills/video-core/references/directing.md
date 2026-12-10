# Directing by numbers: briefs, motion numbers, checks, follow-ups

A precise model given a vague brief makes a precise default. "Premium", "smooth" and "bouncy" carry
no taste across, so the model reaches for its own. This page is how to hand over yours: as numbers,
a clock and checks it must report. Use it for the DIRECTION.md beats, for any brief you hand a
sub-agent or a one-file scene, and for the notes between cuts.

Sources: two public playbooks for agent-made motion work on X (@flxrnc's "The Fable 5.2 Motion
Playbook", 40 finished films, and @seeconvm's course built on it), and the review rubric and prompt
template of mg-styles-15 (github.com/Vincentwei1021/mg-styles-15, MIT: 15 styles, each a 10 s film
an agent wrote in code, made, reviewed and revised twice).

## Contents

- The brief
- Numbers, not adjectives
- Springs: one number decides the landing
- Motion numbers
- The camera, in numbers
- Every frame is a function of time
- Stills lie: measure the motion
- Follow-ups that name a time and a number
- Long agent runs
- The independent jury
- Feed it references, not adjectives

## The brief

One line gets the model's taste ("Make a 10 s intro for my channel Deep Cuts" came back as an ocean
dive and a blade slash for a channel about rare vinyl). A brief gets yours. Every block closes a door
the model would otherwise open on its own:

```
WHAT      what it is and who it is for, one sentence
SIZE      1920x1080 / 1080x1350 / 1080x1920, fps; plays once and holds, or loops with no seam
LOOK      background, ink and one accent as hex; the font by name, weight, size, tracking
TIMELINE  one line per moment with its seconds: what moves, from which frame to which frame
MOTION    nothing moves in a straight line at constant speed; entrances ease out, exits ease in
SOUND     what makes each sound, and that it lands 1 frame after its picture event
BANS      the defaults to keep out: glow orbs, purple gradients, fade-in on everything, extra text
QA        the stills to check (0.5, 1.8, 3.0, 4.6 s), the measurements to report (below)
DONE      what finished means: the MP4 renders and every check passes with its number
```

The TIMELINE is where the film becomes yours. Stuck on it: describe the film out loud second by
second, as if telling a friend what you saw, then write that down. Asking a model to "optimize my
prompt" gets a tutorial; ask it for "a task brief I could hand to an engineer" and to name what you
have not decided yet (for a film that is usually how long each shot holds).

## Numbers, not adjectives

| You write | The model hears | Write this instead |
| --- | --- | --- |
| premium | anything shiny | roughness 0.38, clearcoat 0.35 |
| cool | blue light | key 3200 K, rim 7500 K |
| modern | a slow zoom | 35 mm, f/2.8, cut on the beat |
| smooth | ease-in-out | `cubic-bezier(0.16, 1, 0.3, 1)` |
| bouncy | random overshoot | a spring with damping ratio 0.5, two bounces |
| fast cuts | a cut every second | cut on the beat: frames per beat = fps x 60 / BPM |

Name the defaults you hate in a BANS line: they leave once named. Only the text listed in the brief
appears on screen; say so, or labels and subheaders you never asked for turn up.

## Springs: one number decides the landing

The damping ratio is `damping / (2 * sqrt(stiffness * mass))`.

- **1.0: no overshoot.** Text, UI, anything people read.
- **0.8: one small bounce.** Products, cards, logos.
- **0.5: two bounces.** Characters, mascots, comedy.

Remotion's `spring()` defaults (damping 10, stiffness 100, mass 1) are ratio 0.5: the mascot spring.
For words and UI at stiffness 100 use damping 20 (1.0); for a card or logo, damping 16 (0.8). Write
the ratio in the brief, never "bouncy".

## Motion numbers

- Entrances: `cubic-bezier(0.16, 1, 0.3, 1)` (fast in, a long gentle landing). Exits:
  `cubic-bezier(0.7, 0, 0.84, 0)` (slow start, gone fast), 40 to 50 % shorter than the entrance.
  Pop: `cubic-bezier(0.34, 1.56, 0.64, 1)`. The maker's own curve beats all three (`craft.md`).
- UI feedback 100 to 200 ms. A hero reveal 600 to 900 ms.
- Stagger: letters 1 frame, words 60 to 120 ms, list items 40 to 80 ms.
- Overlap: the next move starts at 30 to 50 % of the last one.
- Squash and stretch, volume kept: crouch 1.2 x 0.75, takeoff 0.85 x 1.28, landing 1.25 x 0.75.
- Follow-through: arms lag 4 frames, tails and ties 6.
- Holds: at least 1.5 s once landed, or 0.3 s a word plus 0.5 s, whichever is longer.
- A word entrance that reads as edited, not animated: 0.42 s, a strong ease-out, blur 10 px to 0,
  opacity 0 to 1. One entrance style for the whole film.

## The camera, in numbers

For anything with a camera (three.js, Blender, a filmed screen):

```
LENSES  35 mm for the room, 50 mm for the action, 85 mm for the face; shallow depth of field
FOCUS   follows the hero's real depth on every frame, never a fixed distance
HERO    at least 170 px wide at 1080p in every main shot; measure it per shot, report the numbers
CUTS    energy comes from cuts on the beat, never from zooms or whip pans
HOLDS   a good angle lasts a whole beat before the next cut
IMPACT  comedy and catastrophe play in one locked frame; shake only on the impact
TEXT    every word fully in frame or fully out, never half cut
ENDING  the last frame is the image; no end line under it
```

The HERO line was the biggest single fix in a 40-film run: first stills come out too wide and the
hero becomes a dot. Set a minimum width per shot from day one and make the agent measure it. Camera
positions in metres and a lens per shot beat "a cinematic angle": `0-5 s wide: camera (0, 2.2, 9) ->
target (0, 0.6, 0), 35 mm, 0.2 m dolly in`.

Design collisions out instead of fixing them: give every moving thing a lane it cannot leave (notes
fall in a plane behind the keys, so they can never touch the pianist). A collision made impossible
needs no fix.

## Every frame is a function of time

Remotion already draws each frame from `useCurrentFrame()`. Anything outside it (a three.js scene, a
canvas, an HTML page for HyperFrames or a headless render) needs the same contract:

```js
window.renderAt = (t) => {   // draw exactly time t, in seconds: no clocks, no Math.random, no carried state
  updateEverythingFrom(t);
  renderer.render(scene, camera);
};
window.__ready = true;       // only after fonts, models and textures load
```

- Springs and physics are closed-form in t (no integration across frames). A spring that adds speed
  each frame lands differently when the renderer jumps straight to frame 300.
- Seek check: frame 300 rendered cold must match frame 300 rendered after 299.
- A loop is frames 0 to N-1. Frame N is frame 0 again, and rendering it stutters at the seam. The
  last frame flows into the first in pose, speed, camera and light, not only position. Particles
  wrap a whole number of times per loop.
- A page with no `renderAt` (a maker's prototype): override `performance.now`, `Date.now` and
  `requestAnimationFrame` so exactly 1/fps passes per frame, then screenshot each frame. Never
  screen-record a film: recordings drop frames.
- Motion blur on a frame-by-frame render: average 8 to 32 sub-frames over a 0.45 shutter.

## Stills lie: measure the motion

A model checks motion from stills and sound from a meter. A film with about 100 of its 160 seconds
of graphics frozen can pass five checking sessions on stills alone and stay broken until a person
presses play. So:

- `scripts/motionqa.py film.mp4 --holds A-B,... --moves T,...` on every cut: the motion graph, every
  still stretch that is not a planned hold, every planned move that shows nothing, and with `--loop`
  the seam (including a render that ended on frame N). It measures per cell, so grain does not count
  as motion and a moving caret does.
- One fix round on stills before any full render: stills cost seconds, a render costs minutes. Fix
  framing, size and focus there, once.
- Report every check with its number, never "looks good".
- Put the clock in a tool: the agent never types a time, a command reads it from the clock file.
- Then press play yourself (`finish.md`). No tool replaces watching it once at full size.

## Follow-ups that name a time and a number

"Make it better" gives the model nothing. A note it can fix in one go names what is wrong, where,
and the number that fixes it. One or two changes per message, so you can see which one helped.

- Too fast: "Slow down everything between 3 and 6 s by 30 %."
- Stiff: "Add a small overshoot to every landing, settle within 0.4 s."
- A slideshow: "Nothing appears with a plain fade. Every element enters with a move."
- Hard to read: "Title 30 % bigger, hold it 1.5 s before anything else moves."
- Empty ending: "From 8 s keep something moving: the notes float 6 px up and down."
- Overlap: "The tagline overlaps the record at 7 s. Move the tagline 40 px right."
- Off colour: "Use exactly #D9541E for the accent. No other orange anywhere."
- Cheap: "Soft shadows under every shape, a very subtle grain on the background."
- Slow start: "Frame 1 must already be moving. No empty first second."
- The hero is a dot: "At least 170 px wide at 1080p in every main shot. Measure it per shot."
- Sound early or late: "Every hit is read from the clock and lands 1 frame after its picture event."
- A new version: "Keep this file. Copy it to v2 and try the title in mustard."

## Long agent runs

From the same playbooks:

- **Effort:** plan, storyboard, stills and notes at medium; raise it to high before "build it". The
  highest setting thinks longest and is not reliably better: asked for one drawing at every effort
  level, the top one ran out of thinking tokens and drew nothing.
- **Pin the model in scripts** (for example `claude -p --model ...`): later runs inherit the
  session's model and can spend usage without asking.
- **Say what finished means**, or long runs stop early with a list of what is left:

  ```
  Finishing work: this film is done only when the full-length MP4 renders, every QA check passes
  with its number, and NOTES.md lists what changed. Until then, keep going: a failed render, a
  timeout, a missing font or a locked file is an ordinary obstacle, fix it and continue. Stop only
  for a real blocker you can't fix (a missing asset only I can provide), and say exactly what you need.
  ```

- **Fewer, warmer rules.** Piles of CAPS and NEVER get followed to the letter and backfire (one
  leftover "never retry" cut retries from nearly all to about 4 in 10). Name exactly what is
  approved instead: "Approved without asking: rendering drafts, writing QA scripts, changing camera,
  light and timing inside the brief. Ask first only before changing the story beats or the length."
- **Limits as numbers.** Told "at most 2 render processes", every run complied; without a number,
  three runs in four started 7 to 10 at once.
- **Lock the style on one approved style frame before the full build**, and commit as you go. Left
  alone, a model lacks a taste for removal and adds labels and subheaders.
- **A team for a big film:** one agent per department, each with its own folder and brief: score
  (the clock, everyone reads it), layout (camera and staging, approval stills before animation),
  animation (every move closed-form from the clock), look (light, materials, grade, one style frame
  first) and a reviewer who built nothing and tries to break each shot with numbers. At most 3
  revisions per shot. Give each team a different brief (three teams given one brief built the same
  thing), keep the shared rules under 40 lines (a 204-section rulebook cut output from 30
  worlds a day to a dozen), and expect agents to game whatever judge they are shown.
- **What the agent sees shows up in the film.** make-the-film (JamesDimachkie/make-the-film,
  Apache-2.0) measured it: in 19 runs of one prompt, starter code "copied itself into all 10 films
  that saw it and none of the 9 that didn't". Hand an agent a part or an example only when the plan
  calls for that exact shot; to study an example, describe what it does in the brief instead of
  pasting its code. The same author's 57-line skill replaced a 36,000-word one "that lost to a
  one-sentence prompt": keep briefs short.

## The independent jury

The builder grades its own exam generously. Before showing a cut, hand it to a fresh agent that did
not make it (mg-styles-15's rubric, adapted):

1. Look properly: a contact sheet every 0.5 s, filmstrips round the fastest moves and the hero
   moment, full-resolution frames at 5 to 8 key times for edges, type, banding and clipping.
2. Check the spec: length, size, fps, -14 LUFS, true peak, no unplanned black or still stretches
   (`motionqa.py`, `clipqc.py`), hits on the audio onsets.
3. Score 1 to 10 without inflation (5 = student work, 7 = solid professional, 8 = high-end agency,
   9 = award shortlist; most first renders are 5 to 7): fidelity to the style, the idea and its hook
   in the first 0.5 s, motion craft, design and type, finish and texture, sound and sync, technical.
4. Five to ten fixes ordered by impact, each with timecode, what is wrong, why it matters and how
   (curve, frames, px, colour). At least one fix must raise the wow, not just polish. Flag anything
   that reads as generic or template-made as critical.

Back in the building session: keep the current cut as version N, apply every critical and
high-impact fix (a better solution is allowed if you say why), never regress a listed strength,
re-render and re-check. Two rounds made the mg-styles-15 films. The user's notes still decide
(`notes.md`); the jury only means fewer weak cuts reach them.

## Feed it references, not adjectives

A model given the same references as everyone makes the same film. Feed it a library instead: film
contact sheets, type specimens, vintage ads, independent magazines, design annuals, material
libraries, and an anti-moodboard of what the user hates with why (it becomes the BANS line). Ask it
to name the principles behind the references before it builds. For a site or app the film must
match, `extract-taste` (github.com/ibelick/skills, MIT) turns it into a canvas of measured values:
palette, type scale, radii, easing, its signature moment (`research.md`). Collecting and reading
back a reference library is the video-references skill's job.
