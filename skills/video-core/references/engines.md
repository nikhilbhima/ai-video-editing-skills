# Engines: Remotion, HyperFrames, Python

The picture is code. Pick the engine in the plan and say why. `CORE` is the video-core folder.

- **Remotion** (the default where it makes the best film): React components rendered frame by
  frame; motion graphics, rebuilt UI, text landing on the voice, true motion blur. Free for
  individuals and companies of up to 3 people; a company of 4 or more needs a Remotion company
  licence. Say this in the plan when it applies.
- **HyperFrames** (by HeyGen, Apache-2.0, no licence limits): an HTML page with a paused GSAP
  timeline rendered to video. Pick it when the product is a web app whose real HTML and CSS you can
  reuse, when the team prefers HTML to React, or when a company of 4 or more has no Remotion licence.
- **Python + ffmpeg** (the engine-free styles: photo films, talk clips, match cuts): numpy, OpenCV
  and ffmpeg, no browser and no Remotion licence. `scripts/photofilm.py` is a small engine for films
  made from photos and phone clips.

## Contents

- Rules for every engine
- Remotion: start, patterns, rendering, gotchas
- Product UI
- Shortening a finished film
- HyperFrames: setup, pattern, gotchas
- Rendering on a small machine

## Rules for every engine

- Every frame is a pure function of time: no timers, no unseeded `Math.random()`, no CSS
  transitions, no state carried between frames (`directing.md`, Every frame is a function of time).
- Every time comes from the one clock file (`workflow.md`).
- Render the picture muted; `master.py` puts the mix on it.
- 1920x1080 at 30 fps is the default for X. A vertical cut is a second composition at 1080x1920 that
  reuses the scenes with a different layout, not a crop.

## Remotion: start, patterns, rendering, gotchas

Start from a style skill's starter when it has one (product-film ships one), or
`npx create-video@latest`. Keep every `remotion` and `@remotion/*` package on the same exact
version. For API detail, Remotion's own skills (`npx skills add remotion-dev/skills`) are good.

A starter worth having: `src/data/timeline.json` (the clock), `src/lib/time.ts` (BPM, `bar(n)`,
beat times from the clock), `src/lib/ease.ts` (an ease-out curve, `prog(t, start, duration)`),
`src/lib/fx.ts` (a seeded decaying `shake(t, hits)` and `flash(t, hits)`), grain, word-by-word
text and a lockup.

Patterns, as mechanisms:

- **Words on a voice:** each word rises out of a blur at its spoken time; phrases rise from a mask,
  earlier ones step back to grey, brand words in the accent.
- **Hits that move the frame:** one list of hit times drives a shake, a scale kick and a warm flash;
  cinema bars that slam shut and blast open.
- **True motion blur:** `CameraMotionBlur` (shutter angle 240, 7 samples) only while the speed is
  high; its children need a transparent background and must read time from `useCurrentFrame()`.
- **A surge on a word:** streaks racing along the line, a colour split on the hit.
- **A blade slice:** the halves slide along the cut and burn out, with no black gap after.
- **Whip pans and tilts:** blur along one axis by speed; one continuous camera through every act.
- **Plates under a 2D camera:** cross-fade lighting plates, hard-cut object states, place overlays
  from a JSON of positions (`blender.md`).
- **Fonts loaded before frames render:** one `delayRender` until every family has loaded.
- **An integration orbit in hand-made 3D:** tilt, perspective, depth sort, path draw-on, items
  travelling the spokes on the beat, a spiral into the hub.
- **A camera into a phone, through real screens:** keys of time, zoom and focus point on the
  screen; iOS pushes and sheets; a drawn phone with a status bar and home indicator.

Rendering:

```bash
npx remotion studio                                                         # preview
npx remotion still src/index.ts Film out/stills/t0007.80.png --frame=234    # one still
npx remotion render src/index.ts Film out/film.mp4 --muted --concurrency=4 --crf=14
```

Always pass the entry file: on macOS (case-insensitive), `npx remotion render Cut3 out.mp4` with a
folder named `cut3/` fails with EISDIR. A 40 s film renders in a few minutes on an M1.

Gotchas:

- New text containers inherit nothing: set the colour, or you get black text on black.
- Clamp every computed array index; a negative index crashes the render.
- `@remotion/effects` (glow, light leak, zoom blur) works only on canvas components.
- `@remotion/transitions`' canvas presentations (`blurSlide`, `zoomBlur`, `dissolve` and others)
  silently drop elements of a busy scene (a dock, a pointer, menu text) while the scene is mounted.
  Use `slide`, `wipe`, `iris`, `fade`, `clockWipe` or `flip`, and check a still from the middle of
  each scene, not only the cut.
- `CameraMotionBlur` renders discrete copies: a fast-expanding ring inside it shows as six rings. End
  the blur window before it, or draw it outside the blur. Its children read time themselves (pass a
  start time, not `t`).
- A Catmull-Rom camera overshoots on a hard stop: add a resting key.
- Grain above about 6 % bloats the file and turns to mush on X.
- On 8 GB, full-size art (4K and up) can fail to decode mid-render: use copies about 1600 px wide.
  Freeze video thumbnails on their first frame (`<Freeze>`), and never ask an `<OffthreadVideo>` for
  frames past the clip's end: the render stalls on a `delayRender` timeout.
- Use Remotion's `<Img>`, not a raw `<img>`: only `<Img>` holds the frame until the picture loads.
- `mix-blend-mode: screen` on a render on black blends with nothing when a parent has a transform,
  opacity or filter: put the blend mode on the outermost transformed wrapper.
- A cut-out person (transparent ProRes 4444) plays with `<OffthreadVideo transparent />`; without the
  flag the alpha turns black.
- Screens drawn with `zIndex` layers cover a status bar that has none: give the status bar a higher one.
- A colour change by blending a fill over dark glass (black to orange) passes through brown. Go
  through white instead: black, a milky flash, then the colour, each step about 0.1 s.
- A black shape on a dark background disappears (a camera cutout, a black pill on black satin): put a wide,
  low radial glow under it, about 0.3 white.
- Two stacked layers faded out together show through each other mid-fade: unmount the covered layer
  as soon as it is fully hidden.
- Glass over a bright band looks busy; over pure black it looks flat. Offset a procedural background
  per scene so the subject sits on mid-dark, bright folds toward the edges, and check it in stills.
- Stills runs leave `remotion-webpack-bundle-*` folders in the temp folder; delete them at the end.

## Product UI

Ask the maker for the real screens before building anything: the design file (Figma), a design
canvas, or screen recordings of the shipped app. Code on a branch can lag the app, and a rebuild
from it reads "vibe coded" to the person who made it.

**From a web page or a design canvas:** serve the files locally and dump each rendered screen with
Chrome's headless shell (Remotion ships one in `node_modules/.remotion/chrome-headless-shell/`),
then turn it into a component with the product-film skill's `dom2tsx.py`, which keeps the markup and
every inline style:

```bash
python3 -m http.server 8766 --directory refs/screens &
"$CHROME" --headless --virtual-time-budget=5000 --dump-dom http://127.0.0.1:8766/board.html > dump/board.html
python3 <product-film>/scripts/dom2tsx.py dump/board.html Board > src/ui/real/board.tsx
```

Cut it down to what the film shows, give it the film's content, and render it beside the source's own
render before wiring it in. Draw phone screens at the phone's logical size (393 x 852). Load the
app's own fonts.

- Rebuild it as components, state by state, from the product's own CSS (colours, radii, shadows,
  sizes), including the small states a user would notice missing.
- Real answers beat written ones: run the request through the product (or its API) and show the
  real output. Reword the request until the real answer fits; never edit the answer.
- Show one window or one element at a time, large.
- Read the app's code for behaviour the designs don't show (a Send button that becomes Stop while an
  answer streams). Let a streamed answer grow line by line.
- Phone details that sell it: a status bar and home indicator above the screens, iOS's own moves (a
  push from the right with the old screen sliding 30 % left, a sheet from the bottom over a dim), a
  clock that matches the story (2:04 for a 2 AM voice note).
- Draw your own phone unless the app is Apple-only: Apple's bezel licence covers Apple-platform apps.
- **The real app, staged:** when the product's own pages run in a test harness, capture them in
  Playwright's WebKit at `deviceScaleFactor: 3` and stage the harness without touching the app.
  `page.clock.install({ time })` sets the clock the film shows (9:41, so greetings and timestamps
  agree); an init script wraps the app's native bridge (for Tauri, `window.__TAURI__`'s `invoke`) to
  answer the names, counts and history the story needs; put away every one-time card (What's new,
  banners) first, then reload. Keep each screen's sample text different: the same line in three
  places reads as a demo.

## Shortening a finished film

To cut a finished Remotion film down without rebuilding it, add a composition that replays it
through an edit list: segments `[from, to, speed]` in the old film's seconds, played back to back.
Map each new frame to an old frame and render the film inside
`<Sequence from={newFrame - oldFrame} layout="none">`. Don't use `<Freeze>` for this: it clamps to
the composition's length (so does the Freeze inside `CameraMotionBlur`). Register the recut as long
as the old film and render `--frames=0-<new length - 1>`. Map the sound through the same list (each
event's time, the voices; replace the score) so picture and sound stay one clock.

## HyperFrames: setup, pattern, gotchas

HeyGen ships its own agent skills (`hyperframes`, `hyperframes-core`, `hyperframes-animation`); if
the user has them, follow those for the API and these skills for direction, sound and checks.

```bash
npx hyperframes init my-film              # Node 22+ and ffmpeg
npx hyperframes telemetry disable         # offer this; telemetry is on by default
npx hyperframes preview                   # Studio preview
npx hyperframes snapshot . --at 3,5.2,7   # stills at chosen seconds
npx hyperframes render --fps 30 --quality high --output renders/film.mp4
```

Pin the exact version (`npx hyperframes@<version>`) once a film starts. Check the catalog
(`npx hyperframes add <name>`) before hand-building a named move.

The pattern that works:

- One paused GSAP timeline on a beat grid: `b(n)` returns the time of beat n, plus an offset for
  the music's first beat.
- Small helpers for every move: `land` and `speak` (split words, stagger them in), `rise`, `fade`,
  `press` and `release` for keys, `punch` on hits, `whip()` and `vpush()` moving two scenes on one
  curve, `smear()` writing a one-axis SVG blur on every seek.
- The product's real UI pieces as HTML and CSS, scaled up.
- Grain as a seeded random stepping at 12 fps.
- Leave the sound out of the composition, or mute it at render: `master.py` adds the mix.

Gotchas:

- `init` may write an agent instructions file into the folder; remove it if the user doesn't want
  one in their repo.
- An outgoing scene under a cover must be `autoAlpha: 0` once the next scene lands.
- A whip pan's incoming scene needs opacity 0 in its `fromTo`, or it shows during pre-roll.
- `snapshot` seeks to the end first, so a `tl.set(..., {autoAlpha: 0})` after a fade can hide that
  scene in every still.
- `check` reads adjacent masked lines with a negative margin as overlapping text; use line-height.
- Headless Chrome screenshots of a playing video can show decode garbage that isn't in the file:
  check frames with ffmpeg.

## Rendering on a small machine

- Remotion: `--concurrency=2` to `4` on 8 GB, and close the browser. The doctor suggests a number.
- HyperFrames: on 8 GB a 55 s vertical with 12 or more videos timed out at 3 workers
  (`CAPTURE_PROTOCOL_TIMEOUT`) on the third render in a row. Render with
  `--workers 2 --protocol-timeout 900000`.
- Delete the old picture before a render and chain the master with `&&`, so a failed render never
  masters the stale picture from the run before.
- Never run two renders, or a render and Blender, at once.
