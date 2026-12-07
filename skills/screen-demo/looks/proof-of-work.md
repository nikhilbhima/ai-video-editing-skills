# Look: the proof-of-work explainer

One workflow, shown step by step on a real example, with receipts. A short 16:9 film: what the
method was for, the example, each step with the tools that did it and the number it produced,
what it cost, how it compares with one plain prompt, and a summary frame people screenshot. No
hype and no call to action. People bookmark it to copy the method; people hiring read it as proof
of skill.

The tone follows honest tool walkthroughs such as Greg Isenberg's (@gregisenberg); the type
follows Instagram business-reel editing: bold kinetic type, key words in an italic serif,
highlight boxes, everything moving.

## When it fits

- The thing to show is a method, workflow or system (research, growth, operations), not a product.
- Every step has a real number and real tools behind it, and the cost is known to the cent.
- The audience wants to copy it, or is judging the maker's skill.
- Poor fit: a product launch (use `../product-film/SKILL.md`), anything without receipts, or a
  method whose steps cannot be shown with real data. A picture of a vague idea reads as filler.

## The shape (about 45 s, every slide two bars)

Measured on a finished film: 46.5 s at 122 BPM, every slide 3.93 s (two bars) starting on a
downbeat. A slide is `8 * 60 / BPM` seconds: 4.0 s at 120 BPM.

| t | Beat |
| --- | --- |
| 0 to 3 s | What was explored, one line in big type ("I've been testing research workflows on a coding agent. This one worked best.") |
| 3 to 7 s | The example and the goal: who it is for, one line on what they do, a small graph of what we want |
| 7 to 30 s | Six steps, one per slide, all on one template: step tag, headline, tools row, the big number, and the right half showing it happen on real rows |
| 30 to 34 s | The same goal as one plain prompt: three paired bars, final outputs only |
| 34 to 38 s | The bill: a receipt that prints, the total, the cost per result |
| 38 to 46.5 s | The summary tree, built node by node, held long enough to screenshot |

Order the steps the way the maker really works (for a list of venues: list them, rank them, then
find the people). Get that order from the maker, not from the data.

### An invented example, to show the shape

A city library wants guests for a local authors' evening. The numbers are invented.

| Step | Headline | Tools row | The number |
| --- | --- | --- | --- |
| 1 | List the *local* publishers | a web search API | 41 publishers |
| 2 | Rank them by books *last year* | the agent reading each catalogue page | 12 kept |
| 3 | Pull the *authors* | the agent reading each catalogue page | 186 authors |
| 4 | Keep the ones *in the city* | a places API | 54 local |
| 5 | Find a *public* contact page | a web search API | 47 found |
| 6 | Write a two-line *invite* | the agent's own model | 47 drafts |

Plain prompt against the method: authors found 9 against 54, contact pages 4 against 47, invites
9 against 47. The bill: $0.61, about 1.3 cents an invite.

## The craft

- **One template for every step,** so the viewer learns where to look once: a solid coloured
  number tag, a bold headline with one or two words in an italic serif, the tools as logos with
  their names, a number that counts up and lands, and a visual of real rows (masked where private)
  or a short retimed clip of that step's real run (`references/recording.md`).
- **A world carousel, not cuts.** Slides sit side by side on one canvas (`x = k * 1920`) and an
  eased camera glides 0.8 s between them, with motion blur only while panning. Each slide pushes
  in about 3.5% while it holds. A dot grid behind drifts a little slower than the camera.
- **A fixed progress bar** along the bottom: one labelled dot per slide, the fill running all the
  time, each dot filling the moment its slide arrives. The viewer always knows how long is left.
- **Type at reel size** on a 1920x1080 frame: headlines 96 to 120 px, numbers about 220 px, tool
  logos 100 px. No small monospaced labels like "step 1 of 6": they read as a generic AI template.
  The solid tag replaces every kicker.
- **The tools shown as they were used.** A gateway the agent called (a marketplace or a connector)
  is one node with the tools under it, never a count like "8 tools".
- **The summary tree is the last frame:** the brief, the agent that ran it, the six steps, the
  tools under each, everything joining into the result and the bill. It builds top to bottom while
  the camera eases from 1.12x on the top to the full frame. That frame is the post's image.
- **One clock file** read by the picture and by `../video-core/scripts/mix.py`, so sound and
  picture never drift. Each step's own animation runs on a faster clock inside its slide (0.6 of
  the slide's time) so every visual finishes before the camera moves on.

## Steps for this look

These replace steps 5 to 7 of `SKILL.md`; the rest is the same.

1. **The real run first.** Run the workflow on the example end to end. Save every output file and
   the provider's own billing records for the run.
2. **Ask the maker** for the step order, the opening line in their words, and the example. Make
   clear on screen or in the post that the example is an example, not a client.
3. **Write `DIRECTION.md`:** every number that will be on screen, and the file or billing record
   it comes from. Show it to the user and wait for a yes.
4. **Pick the tempo,** then the slide length (two bars). Build the carousel in Remotion from the
   clock file.
5. **Recheck every number** against the provider's own billing records before the final render.
   A log line once showed 5 cents for a step the billing records put at 10 cents.
6. **Export the summary frame** as a PNG at 2x for the post.

## Sound

A calm, steady bed with no drop and no hits. A generated instrumental take
(`../video-core/scripts/music.py`, a few cents a take; ask before spending) or a CC0 track,
cut inside its steady groove with a 1.5 s fade-in, sped up 1 or 2 percent (`atempo=1.015`) so its
bars land on the slide grid, and limited so the drums do not pump. Measure the grid with
`../video-core/scripts/beatgrid.py`. Effects are quiet ticks where something lands (a number, a tool, a dot) and
nothing else changes: `sfxgen.py` `tick.wav`. No whooshes, glitches or risers. Mix to -14 LUFS
with `mix.py` and run `mixcheck.py`.

## Facts are the film

- Every number on screen comes from a file or a billing record, named in `DIRECTION.md`.
- Compare final outputs only: the finished method against one plain prompt, on the same example.
- Mask emails to their first letter (`references/privacy.md`).
- Costs to the cent, from the provider's records, not from what the agent printed.

## How it is posted

On X, the summary frame as the image does more than the whole film: it is the method in one look,
read in two seconds. Post a short line (what the workflow does, the example, the result) with that
image, and put the film and a link to a full write-up in the reply.

## Rights

Third-party logos are shown to name the tools that were used (nominative use). Fetch them per film
from each tool's own press page; never commit them to a shared repo. Instrument Serif is under the
SIL Open Font License. The music is generated for the film or CC0.
