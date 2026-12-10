# Moves: named edit tricks, and how to build each in code

Editors on Instagram and X name their tricks and post them as tutorials. These are the ones worth
having, studied from public talking-head edits, motion-design reels and agent-made videos, each
rebuilt for Remotion, HyperFrames or ffmpeg.

Two rules first. One move per beat, chosen in the plan, never stacked to make a cut look
"premium". And look in the HyperFrames catalog before hand-building (`npx hyperframes add <name>`,
`tools.md`): several moves below already exist there as blocks.

## Contents

- Captions and words
- Reveals and transitions
- The speaker
- Inserts for a claim
- Layouts
- Effect names editors use
- A finishing pass

## Captions and words

**Box flash.** Every word arrives as a solid white box for 2 frames, then the plain word. From
`words.py` timings: for the first 2 frames of each word, a white rectangle about 1.3 times the
word's width and 1.4 times its cap height, no text; then the word alone. Cheap, works on any talking
clip, reads as deliberate.

**Typed sentence.** Small captions that type on letter by letter with the voice, characters spread
evenly across each word's duration, the sentence building in place and clearing at its end. Small
(about 4 % of frame height) and italic for a quiet, serious film; it lets the picture carry the frame.

**Tracking collapse.** One label word enters with very wide letter spacing (about 0.6 em) that
tightens to normal over about half a second, ease-out. Animate `letter-spacing` on the word; keep
its centre fixed so it closes inward.

**Word echo.** A small sharp word over a huge blurred copy of itself (the copy at 6 to 10 times the
size, 20 to 40 px blur, about 20 % opacity). Depth from one word.

**Flicker-in and outline echo.** The word blinks on and off at random for a few frames before it
settles (seeded random, 6 to 10 frames). Behind it, a copy with no fill and a white stroke (about
3 px at 1080 wide), offset a few pixels.

**Word wall behind a cutout.** Giant condensed serif caps, pale accent at about half opacity,
cropped by both frame edges, sliding sideways with motion blur behind a black-and-white cutout of
the speaker (`scripts/cutout.swift`). The ground swaps between cream and charcoal on each beat.

**Torn-strip headline.** The key line in hand-lettered marker on a torn cream paper strip laid over
the footage, one word under a yellow highlighter, a red scribbled underline drawn on after it lands.
The words enter in 0.42 s with a strong ease-out, blur 10 px to sharp, opacity 0 to 1. Tear the edge
once as an SVG path with seeded noise; never redraw it per frame.

**List items as tags around a prop.** When the speaker lists things while holding or pointing at an
object, each item pops in as a small label around it, one per spoken word ("Flour", "Butter",
"Sugar" around a mixing bowl), tracked to the object.

## Reveals and transitions

**Pixel-edge flash.** On the cut, square blocks (or a fine dot grid) burst in around the frame's
edges in a ragged ring, the centre clear, for about half a second, then vanish. In code: a grid of
cells about an 18th of the frame's width; each cell gets a seeded grey level (30 to 100 %), a
visibility from its distance to the nearest edge plus seeded noise, and a few frames of random on
and off. Composite it additively (`mix-blend-mode: plus-lighter`, or ffmpeg
`blend=all_mode=addition`), tint the white to the brand accent, add a blurred copy for a glow, and a
digital flutter on the sound. For a transition that covers the whole frame, the HyperFrames
`grid-pixelate-wipe` block.

**Card pack swipe.** A stack of collectible cards, one per item in a list; on each beat the front
card lights, a glint crosses it and it swipes off to the right with a turn, and the next comes
forward (the music apps' wrapped trading cards). In code: each card at depth k sits at x = 18k px,
y = -14k px, turned 2.4k degrees, scaled 1 - 0.035k and dimmed about 55 % behind the front; one
counter steps on the beat and drives every card. The swipe starts 0.3 s before the beat and runs
0.42 s (power2.inOut) to x = +1000 px, y = -70 px, 16 degrees; the glint starts 0.14 s before and the
card's name lights 0.2 s before, so the light, not the swipe, lands on the beat. The card face is
part of the look: a foil border (a seven-stop brand gradient behind a 7 px inset), a number
("#03", "03 / 07"), the real logo, an art window, the name. The last card scales about 4.6 times
through the camera into the next scene. Sound: a soft swoosh whose peak sits on the beat. Fits a
list of 5 to 8 items in a vertical film; more reads as scrolling.

**Halftone grow.** A dot grid whose dots grow from nothing until they join and show the next image:
dot radius from 0 to the cell's half-diagonal, optionally driven by the image's brightness so light
areas fill first. Pairs with the two-colour look (`scripts/dither.py`).

**Grid reveal.** The frame split into rows and columns; each cell is a window onto the clip (the
same full-frame video, offset to the cell, `overflow: hidden`), and the cells reveal in a staggered
order: row by row, diagonal, centre-out or seeded random. As a transition, the next clip's grid sits
on top and reveals over the first. More cells read busier. One hero transition per film.

**Grunge reveal.** Over 1 to 2 s, three things at once on the footage: the resolution steps from
coarse blocks (about 64 px) down to full; a brightness key lets the picture build in from its
highlights; a lime-to-green gradient map cycles three times and fades to the true colours, eased.
In code: a canvas or WebGL pass in Remotion, or per-frame numpy like `dither.py`. Use it once, big.

**Portal through a feature.** A circle grows out of something round in the shot (a pupil, a lens, a
clock face) and becomes the window onto the next shot. A circular mask centred on the feature,
radius eased from its size to past the frame's corner. Keeps the cut inside the picture.

**Shape-locked match cut.** A fast run of different images that keeps one shape fixed: every circle
(a plate, a clock, the moon, a wheel) at the same centre and size, each image held 2 to 4 frames,
slow at the ends and fast in the middle. Pull candidates from public-domain collections
(`scripts/museum.py`; `sources.md` has the wider list), CC0 or public domain only. The full recipe
and its scripts are the match-cut skill.

**Shatter.** The frame splits into 8 to 10 rectangular shards of the same footage at different
depths, with dark gaps, flying apart and back. N copies of the clip, each clipped to one rectangle,
each with its own `translateZ` and a small rotation under one perspective camera. The HyperFrames
`vfx-shatter` block does this.

**Layer split.** One photo comes apart into its real objects, floats apart in depth, and goes back
together. After Google DeepMind's Nano Banana 3 launch demo (X, December 2026), which spread a park
photo into five depth layers. Build it in four steps:

- *Cut.* An image model that splits a picture into registered layers does the cutting: Nano Banana
  3's layer decomposition (`google/nano-banana-3/layer-decomposition` on fal) returns 3 to 6
  full-canvas PNGs and fills in the background behind every object. Name each layer in `layers`,
  starting with the clean background, and give the background everything you do not name (the far
  end of a street, a wall), or that part comes back blank. The background arrived last in the list,
  not first: find it as the one fully opaque PNG.
- *More pieces than layers.* Six is the ceiling, so group the objects by distance, then cut each
  layer into its separate objects yourself: label the alpha's connected regions (`scipy.ndimage.label`,
  drop specks under about 2,500 px), save each crop with its offset. Six layers gave ten objects.
- *A photo made for it.* When the photo is generated, ask for objects spaced apart with open space
  around each and at clear depths: people, an animal, a vehicle, trees, buildings, a landmark, sky.
  Touching objects come out as one piece. Stack the pieces back and diff against the source before
  animating (a mean difference of about 5 in 255 is fine); crossfading the original photo over the
  stack at the start and end hides small losses such as birds.
- *The move* (13 s): the photo holds 1 s; the camera swings to about -38° around Y and 9° around X
  at 0.6 scale in 2.5 s `power2.inOut` while the layers spread 250 px apart in Z, back layer first,
  each sheet showing a 2 px outline at about 55 % white; a 2 s orbit while every object lifts 110 px
  off its sheet; the objects lift off upward (0.55 s `power3.in`, front first, 0.06 s apart) as the
  camera comes home flat; a beat on the empty background; then each object flies back in its own
  way, 0.15 to 0.4 s apart: the landmark rises behind a bottom-up `clip-path`, buildings slide in
  from the sides, trees drop, a vehicle drives in, people walk or ride in, the smallest animal
  drops last with `back.out(2)`. Pulling the objects toward the camera instead turned them into
  big see-through ghosts.

In HyperFrames: one `perspective` (about 2300 px) on the scene root, a `preserve-3d` camera, a
`preserve-3d` div per layer, the objects as absolutely placed crops inside. On fal in December 2026
a 2K image cost about $0.08 and a six-layer split about $0.40.

**A heading card that becomes the scene heading.** The chapter title sits alone, big and centred;
then it shrinks into the top-left while the scene's window rises in under it. Draw the heading once
at the big size and only scale and move it (`translateX` from -50 % to 0 with `scale` from 1 to
small/big, origin top-left), so the resting heading lands on the same pixels in every scene. Start
the window about 7 frames after the words move, or the two cross mid-screen. 16 frames for the move.
The first card is whole on frame 0: it is the thumbnail.

**Calendar hub.** A month calendar is the film's map; each date opens into that day's clip. From
@sephmadeit's travel-vlog intro (Instagram, 23K likes, After Effects, already copied by other
editors), measured at 3 frames a second: the film opens close on a soft red disc marking the 30th,
pulls back to a light calendar with a "3 Sept, 2026 Thursday" header, and the disc slides along the
row to the 3rd in about 1 s while the camera pushes in and the grid bends toward the lens (the
weekday labels curve). On the 3rd the disc swells, the day's photo appears inside it about 4 s in,
and it turns into a rounded card with a soft drop shadow; a dark panel listing the day's places
slides in from the right, and one place opens into a card (photo, title, tags) with the footage
playing in it. Build the calendar as HTML, move the disc and the camera with GSAP, and bend the grid
with a barrel warp (a WebGL pass, or ffmpeg's `lenscorrection` on the rendered frames, untested
for this look). Fits a year in review: months or launch days as the cells.

**Design-studio type and image.** A two-colour system (red with white or black) where pictures and
letters trade places. From @dmat.yt's 11-effect breakdown of a "rose petal" studio reel (Instagram,
watched): the subject cut out on white with thin guide lines and red crosshair dots where they
cross; a macro push into the subject; a pixel-block dissolve; a hard smash to red; detailed crops
of the subject in a row, each with a bounding box and corner handles, moving along a curved path;
letters popping in; black to white; the subject rebuilt as a mosaic of square glyphs; and a square
photo standing in for one letter of a word ("STU▢IES"). Every piece is flat: HTML and CSS with a
mask for the cut-out, `grid-pixelate-wipe` for the dissolve.

## The speaker

**Pixel portal.** The speaker appears through a growing ring of chunky square pixels in the brand
colour with a glow. Needs a clean plate: the camera on a tripod and the person out of shot for the
first 2 s, then walking in (tell the user before they film). `cutout.swift` for the matte; a mask of
square blocks on a grid (40 to 80 px at 1080 wide) grows out from a centre with a seeded ragged
edge, the edge blocks filled with the accent and glowing, the person shown only inside the mask.

**Head breaks out of a photo card.** The clip plays inside a rounded card on a plain ground with a
faint dot grid, a big word behind the card, and the speaker's head rises out over the card's top
edge. Two copies of the same clip: one clipped to the card (`overflow: hidden`, radius about 32 px),
one as a cutout clipped to the area above the card's top edge. Grow the card from a small square to
full size while the cutout stays put. A strong speaker intro; the name and role land after it.

**Name and role.** The first time a speaker appears, their name and role, small, 2 to 3 s.

## Inserts for a claim

Short looks that stand in for a sentence nobody wants to read:

- **Globe with arcs**: "used in 25 countries", arcs leaving one city for many. HyperFrames
  `world-map`, `us-map-flow`, or a custom three.js globe.
- **Map route**: a route drawing itself through grey 3D city blocks, for delivery, travel, a journey.
- **Teardown**: the product's parts lifting off in an exploded view (keycaps off a board, layers off
  a phone), for "how it's built". three.js or Blender.
- **Hologram**: a glowing wireframe of boxes or a building, for infrastructure.
- **Swiss grid**: a red block and a black circle on a cream grid with one line of type, for a design
  or principle statement.
- **Ink doodle**: a hand-drawn stick-figure scene, for a relatable before-and-after.

**A number ladder.** Three dated figures, one per beat, each bigger than the last, the biggest last:
"In March 2025 it was valued at about $61 billion. By January, reports said $350 billion. And at
the IPO? About $1.5 trillion." (@dopemotionzone, Instagram). Each figure gets the screen to itself.
When one number has to land hard, show every digit (-$517,505,286,832, not "-$517B": @orbit.media.in
did it as a big red glowing counter over a black-and-white cut-out), or count it up in a giant
dot-matrix figure that gains its suffix as it lands ("100+", the counter act of the promo-teaser
skill, designeraashish/skills, MIT). HyperFrames has `count-up`, `number-wheel` and
`apple-money-count`. Real figures with a source only: no source, no number (`SKILL.md`, rule 2).

**Sound you can see.** Pill-shaped clips with the sound's real waveform as white bars, an accent rim
and a soft glow, in two staggered rows on a glowing line, sliding left past a fixed white playhead;
each sound's name swaps in above as its first loud bar crosses the line. Waveform from
`@remotion/media-utils` or the peaks from `onsets.py`, timed so the crossing frame is the sound's
onset. Made for a voice or audio product.

**Sketch beside the result.** The hand sketch on a small card next to the finished animated UI, the
pair changing together every 1 to 2 s, linked by a hand-drawn arrow. Proof that the result came from
the idea; fits the screen-demo skill's proof-of-work look.

## Layouts

**Letterboxed triptych.** One wide band across the middle of a vertical frame, black above and
below, split into three panels: the subject in the centre, context footage either side, each panel
cutting on its own beat. A red bar over a face's eyes with tiny text inside for a "classified" note.

**Halftone triptych.** A charcoal ground with a faint grid, three tall cards side by side, the
middle one lit; black-and-white halftone cutouts in the cards (`scripts/halftone.py`), red the only
colour, one small white serif word per card, a bold sans label at the foot, a slight colour fringe on
edges. Serious, for a brand's own story or a market explainer.

**Style lookbook.** One subject redrawn in ten styles, about 1.3 s each, with the numbered list of
style names on the left and the current one bold, ending on a 3x3 grid of all of them. As a
deliverable it is a reel; as a tool it is how to pitch a look (`workflow.md`, Pitching the idea).

**Code under the art.** The art fills the top two thirds; below it, a code editor titled with the
file (`sunset.py`), a "running · 30 fps" line, the line drawing the current element highlighted, and
small live counters ("birds 5", "t 03.60s"). Proof that it is made in code. Build the art first and
let a calm layer (snow, drifting light) ease in after the main reveal. Two ways to make the art:
drawn in code (a script fills a grid of letters or dots frame by frame, and the panel shows that same
script), or a moving character (animate it in Blender, build the frames in Three.js, then map each
frame to letters with Three.js's own `AsciiEffect` or to colour halftone dots in code). These reels
ride a real song the person picks, often a choir cover or an instrumental, not a generated bed.
For a loop, give every moving part a whole number of turns per loop: @lucentride.studio's koi pond
sums 40 waves, and each wave's speed is `TAU * turns / LOOP` with `turns` a whole number, so every
wave is back where it started on the last frame and the seam disappears (check it with
`motionqa.py --loop`).

**Stacked eye strips.** A 16:9 band in the middle of a black vertical frame, cut into four thin
horizontal strips, each showing one person's eyes and brow, on a saturated red ground: one strip per
person in the story, for "everyone in the crew has a role" (@propaganda_university, Instagram).

**One person in colour.** A desaturated 16:9 crowd with only the person the line is about in colour,
a faint 3x3 grid over the band and their name small in serif caps at the left (@monkeymotionss).
The person comes from `cutout.swift` over a grey copy of the same frame (`hue=s=0`).

**Grid lines over footage.** Thin black lines (about 2 px) cut full-bleed footage into uneven panels
like a layout grid, with a fine pixel-mesh texture over everything and the title in big lowercase
with a small line under it (@kreatize_). Calm and editorial; suits a serious story.

**Breakdown reel.** For a how-to post about an edit: the creator talking on camera inside a paper
border, a numbered list ("SFX breakdown:", "Effects breakdown:") at the top left that fills in one
line as each item plays, and the edit itself as a rounded inset in the lower third. From @dmat.yt's
breakdowns (Instagram). His end on a "comment EFFECTS" gate; end on the answer instead.

**Same prompt, two panes.** Split screen, the loser's pane tinted red and the winner's green, the same
prompt over both, one stat pill under each (lines, time, tokens).

**Notification sign-off.** The brand arrives at the end as a push banner sliding down over the last
image, not as a logo card.

**Before-and-after.** The original and the edit on one clock, side by side, same size, one plain crop
of the original. The talk-clips skill has the full method and its `compare.py`.

## Effect names editors use

When someone names an effect, find it in the HyperFrames catalog before building it
(`npx hyperframes catalog --query "<the name>"`). The names below come from two motion-design
breakdowns (@dmat.yt, 27 and 11 effects); the catalog item that does the job follows each.

- Kinetic typography: `kinetic-center-build`, `caption-kinetic-slam`. Text scramble: `scramble-reveal`,
  `matrix-decode`. Letters popping, per-letter swaps: `bottom-up-letters`, `kinetic-type-swap`.
- Text blur swap, gradient blur mask: `blur-in`, `focus-blur-resolve`, `transitions-blur`.
- 3D parallax: `parallax-zoom`, `parallax-device-dive`. Tunnel zoom: `gallery-tunnel`,
  `zoom-through-transition`. 3D mockup spin, mockup compositing: `ui-3d-reveal`, `transitions-3d`.
- Perspective grid: `perspective-marquee`. Grid or isometric stagger pop: `stagger-lattice`,
  `grid-card-assemble`. 3D card fan: start from Card pack swipe above.
- Light trails, bloom glow, glass light sweep: `light-sweep-pass`, `gloss-sweep`, `light-leak`.
- Overshoot scale pop: `spring-pop`, `number-pop-in`. Shape layer morph: `morph-swap`,
  `facet-morph`. Orbiting gradient blur: `mesh-gradient`, `flowing-gradient`.
- Pixel block mask, pixel block dissolve: `grid-pixelate-wipe`. Number counter: `count-up`,
  `number-wheel`. Hard smash, black to white: a cut on the hit, `flash-through-white`.
- Not in the catalog, build by hand: line collapse reveal (lines draw in, then fold into the next
  picture), 3D ribbon reveal and 3D shape burst (three.js), physics text (a seeded 2D physics step
  per frame, so every render is the same), glyph mosaic (the subject redrawn as square glyphs, as
  in `dither.py`), crops on a curved path (see Design-studio type and image).

## A finishing pass

Editors finish a cut the way a colourist would: a soft vignette, a little chromatic aberration at
the edges, fine noise, and graphics stepping at 12 frames a second ("posterize time") while the
footage stays at full rate. Starting values (tested with ffmpeg 7):

```
ffmpeg -i cut.mp4 -vf "vignette=PI/5,rgbashift=rh=-2:bh=2,noise=alls=8:allf=t" out.mp4
```

In Remotion, step only the graphics layer: at 24 fps, `const f = Math.floor(frame / 2) * 2` gives 12
steps a second; at 30 fps step every 3 frames (10 a second). Apply the pass to footage and graphics,
never to captions. Keep it subtle: the viewer should feel it, not see it.

Treatments for found images, each tested the same way: thermal
`format=gray,format=yuv420p,pseudocolor=p=turbo`; colour split `rgbashift=rh=-6:bh=6`; two-colour
dots `scripts/dither.py`.
