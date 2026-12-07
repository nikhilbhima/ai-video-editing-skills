# Motion: paper moves in steps, the camera glides

How things move in a paper collage, with durations, and the Remotion code for the two clocks. The
HyperFrames equivalents are at the end.

## Contents

- Two clocks
- Boil
- Entrances
- Camera
- Transitions
- Maps and charts in motion
- Timing rules
- Remotion snippets
- HyperFrames equivalents

## Two clocks

- **Elements** (pieces, tags, bars, routes, marks) take a new pose 12 times a second, like stop
  motion shot on twos. Eases still shape the move, but they are sampled on that grid.
- **The camera** (push, pan, parallax, zoom-through) moves smoothly at the render rate.
- The contrast is the style: hand-placed paper under a smooth lens. Stepping the camera too reads as
  a low frame rate; stepping nothing reads as clip art.
- Render at 24 fps when the platform allows it: 12 steps a second is then exactly every 2nd frame.
  At 30 fps the same grid gives holds of 2 and 3 frames, which still reads as stop motion.
- Captions of the voice are not stepped: they cut on the word.

## Boil

A held piece is never perfectly still. It re-poses every 2 element steps (6 times a second):

| What | Move | Rotate |
| --- | --- | --- |
| Photo and cut-out pieces | up to 1.5 px | up to 0.4 degrees |
| Drawn marks (circles, arrows, underlines) | up to 3 px, and the stroke's wobble re-drawn | up to 0.8 degrees |
| Ground, full-frame plates, the caption rail | none | none |

- Seed every pose from the piece's id and the pose number. Never `Math.random()`: a render that
  changes between runs cannot be checked or re-rendered for a fix.
- Boil is texture, not motion. A 4 s hold where only the boil moves is still a dead hold. Keep one
  switch (a `boil` prop or variable) to turn it off, and run the motion check with it off (SKILL.md,
  Checks).

## Entrances

Durations at 12 steps a second. Each landing gets one paper sound on the step it lands (sound.md).

| Move | What happens | Duration | Ease |
| --- | --- | --- | --- |
| Drop on | falls from 6 to 10% of the frame above its rest, 6 degrees off its rest angle, lands, settles; its shadow goes from lifted to resting | 0.35 s, then 0.15 s settle | out back (1.6) |
| Pop | appears at 1.10 scale and settles to 1.0 | 0.3 s | out back (1.6) |
| Slide in | from off frame on a slight arc, turning 4 to 8 degrees into its rest angle | 0.5 to 0.7 s | out cubic |
| Rise from behind | the subject rises from behind a torn band or a strip's edge, from 35 to 70% of its height below | 1.0 to 1.6 s | out quart |
| Tear away | a torn strip lifts off what is under it, moving and turning 12 to 20 degrees | 0.4 to 0.6 s | in cubic |
| Peel | a piece turns on one edge, 0 to 75 degrees, perspective 1200 px | 0.5 s | in cubic |
| Stamp | from 1.4 scale to 1.0 in 2 steps, at -8 degrees | 0.17 s | stepped |
| Type on | a label's letters appear at 14 to 20 a second, on the step grid | the text's length | none |
| Draw on | a circle, arrow or underline strokes on | 0.4 to 0.5 s | out cubic |
| Break out | a photo sits in a card; a cut-out copy of its subject is drawn over the card's top edge, so the subject steps out of its frame; the card grows from 60% to full while the cut-out holds still | 0.6 to 0.8 s | out cubic |

- A group lands 0.12 to 0.2 s apart, never all at once.
- Most pieces never exit: the camera leaves them, or a transition covers them. When one must go,
  slide it out in 0.35 s (in cubic) or cover it with the next layer.

## Camera

- **Resting push:** 3 to 4% of scale over a beat, linear. The frame never sits dead.
- **Pan with parallax:** each layer moves by the camera's offset times its depth. Ground 0.3,
  context plates 0.6, the subject plane 1.0, depth pieces at the edges 1.4. Pan at 2 to 5% of the
  frame's width a second.
- **Push into a photo:** 1.0 to 1.4 s, ease in quart, to 4.5 to 7x on the detail that matters. At the
  end the photo's background drops away and the cut-out of that detail, on paper, becomes the next
  scene's subject. Line it up across the cut: centre within 30 px and size within 10%, measured on
  the last frame before and the first frame after, not guessed.
- **Only push in when the payoff is inside the photo:** either the subject lifts off its plate as
  above, or the photo holds near full frame while labels and marks draw on it. A push that cuts to
  something unrelated is a transition pretending to be a reveal.
- **Pull-out arrival:** from 3x to 1x in 1.1 s, ease out expo, with the last scene's subject landing
  as one piece of the new layout.
- **Drive past:** a vehicle (a bicycle, a tram) crosses on its own parallax layer and bobs on the
  step grid: 2 to 4 px down, then back, over 4 steps. It leaves the frame the moment it fills it.
- **Whip** between scenes: 0.25 s with 20 to 40 px of motion blur along the move.
- Depth pieces at the edges stay blurred 6 to 12 px. Never blur the subject.

## Transitions

Pick at most four kinds for a film, and keep the torn rip as the signature.

1. **Torn rip:** the old frame tears along an edge that crosses in 0.5 to 0.7 s, its pale paper core
   showing, and the torn half lifts away on a shadow. Remotion: a `clip-path` polygon whose torn edge
   is made once (seeded) and moved across, with a `paper.py strip` riding the edge for the core.
2. **Scraps:** 4 to 8 torn scraps cover the frame and flutter away in a stagger, revealing the next
   scene.
3. **Zoom-through:** the push into a photo above.
4. **Slide-over:** the next scene arrives as a big paper card sliding over the old one in 0.5 s,
   casting its shadow on it.
5. **Circle:** an accent paper disc grows from behind something round (a wheel, a clock face) until
   it covers the frame and becomes the next ground. Step its radius through 30, 72, 94 and 100% of
   full in about 0.45 s.
6. **Shape match:** a wheel in 1890 cuts to a wheel today at the same centre and size (the
   match-cut skill does this well).

A plain cut between scenes is fine when the new frame has a piece landing within 0.2 s.

## Maps and charts in motion

- **Map:** the camera pushes 8 to 12% into the map card while the route draws at 300 to 500 px a
  second on the step grid. Pins drop as the route reaches them, each with a tap. Place tags type on.
- **Chart:** bars grow from 0 to their value in 0.6 to 1.0 s in steps, 0.12 s apart. Each value tag
  drops on as its bar stops. The bar that matters gets the accent and a hand circle, last.

## Timing rules

- The first frame is already a composed collage: it is the thumbnail. The first piece lands within
  0.3 s.
- An authored event (a landing, a label, a draw-on, a camera move starting, a transition) at least
  every 3 s; aim for one every 1.5 to 2.5 s. Write the events into the timeline and check the gaps
  (SKILL.md, Checks).
- A piece lands on the stressed word of its line (word times from `../video-core/scripts/words.py`).
  The picture may lead the voice by up to 1 s; it never lags by more than 0.2 s.
- A held pause before a reveal is 0.3 to 0.75 s. Over 3 s is a planning mistake.

## Remotion snippets

Shared helpers, for example in `src/lib/paper.ts`:

```tsx
import {Easing, interpolate, random} from 'remotion';

export const STEPS = 12; // element poses a second

// The frame on the 12-a-second grid. Every element reads this, never the raw frame.
export const stepped = (frame: number, fps: number, steps = STEPS) =>
  (Math.floor((frame / fps) * steps) * fps) / steps;

// A seeded jitter for a held piece: the same id and pose give the same jitter on every render.
export const boil = (id: string, sf: number, fps: number, on = true, px = 1.5, deg = 0.4, every = 2) => {
  if (!on) return {x: 0, y: 0, r: 0};
  const pose = Math.floor(((sf / fps) * STEPS) / every);
  const j = (k: string) => (random(`${id}:${k}:${pose}`) - 0.5) * 2;
  return {x: j('x') * px, y: j('y') * px, r: j('r') * deg};
};

// 0 to 1 (with a little overshoot) for a piece landing at `at` seconds.
export const landing = (sf: number, fps: number, at: number, dur = 0.35) =>
  interpolate(sf, [at * fps, (at + dur) * fps], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.back(1.6)),
  });
```

A piece that drops on, with its shadow following its height:

```tsx
import {Img, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {boil, landing, stepped} from './lib/paper';

type PieceProps = {id: string; src: string; x: number; y: number; w: number; rot: number; at: number; boilOn?: boolean};

export const Piece: React.FC<PieceProps> = ({id, src, x, y, w, rot, at, boilOn = true}) => {
  const frame = useCurrentFrame();
  const {fps, height} = useVideoConfig();
  const sf = stepped(frame, fps);
  const p = landing(sf, fps, at);
  const air = 1 - p; // 1 in the air, 0 at rest, a little below 0 in the overshoot (the settle)
  const b = boil(id, sf, fps, boilOn && sf >= (at + 0.35) * fps);
  return (
    <Img
      src={staticFile(src)}
      style={{
        position: 'absolute', left: x, top: y, width: w,
        opacity: sf >= at * fps ? 1 : 0,
        transform: `translate(${b.x}px, ${b.y - 0.08 * height * air}px) rotate(${rot + b.r + 6 * air}deg) scale(${1 + 0.06 * air})`,
        filter: `drop-shadow(0 1px 1.5px rgba(43,33,24,${0.35 * (1 - air)})) drop-shadow(${6 + 8 * air}px ${12 + 14 * air}px ${14 + 14 * air}px rgba(43,33,24,${0.28 - 0.06 * air}))`,
      }}
    />
  );
};
```

The camera reads the raw frame (smooth), and each layer takes it times its depth:

```tsx
import {AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';

type Cam = {x: number; y: number; z: number};

export const Layer: React.FC<{depth: number; cam: Cam; children: React.ReactNode}> = ({depth, cam, children}) => (
  <AbsoluteFill style={{
    transform: `translate(${-cam.x * depth}px, ${-cam.y * depth}px) scale(${1 + (cam.z - 1) * depth})`,
    transformOrigin: '50% 50%',
  }}>
    {children}
  </AbsoluteFill>
);

export const useCam = (seconds: number, panPx: number, push = 0.04): Cam => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = interpolate(frame, [0, seconds * fps], [0, 1], {
    extrapolateRight: 'clamp',
    easing: Easing.inOut(Easing.cubic),
  });
  return {x: panPx * t, y: 0, z: 1 + push * t};
};
```

In a scene: `const cam = useCam(5, 120);` then `<Layer depth={0.3} cam={cam}>` for the ground,
`0.6` for plates, `1` for the subject and `1.4` for the edge pieces.

## HyperFrames equivalents

HyperFrames (Apache-2.0) has ready blocks for most of this (`npx hyperframes add <name>`, then
`../video-core/references/engines.md`):

- `stop-motion-cadence`: the stepped clock (8, 10 or 12 a second) with a 2-step boil.
- `hw-boil`, `hw-arrow`, `hw-callout-circle`, `marker-highlight`, `vox-annotate`: hand-drawn marks
  that draw on and boil.
- `torn-paper-rip` (direction, tone, roughness 20 to 90) and `paper-collage-reveal` (4 to 8 scraps):
  the two paper transitions.
- `grain-overlay`, `halftone-field`: texture.
- `world-map`, `us-map-flow`, `data-chart`: maps and charts to re-skin as paper cards.

In GSAP, step an element's ease instead of its time: sample the ease at `floor(p * n) / n`, where
`n` is the tween's duration times 12. Keep the camera's tweens unstepped.
