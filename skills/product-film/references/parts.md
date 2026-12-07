# Parts: borrowed motion for common product-film shots

`parts/` holds open-source Remotion pieces for shots most software films need: a real capture
with the camera pushing in, a desktop pointer that clicks, an agent's steps, an AI answer
streaming, a terminal, a laptop, code that rewrites itself, bar and line charts, a macOS
notification, a whip pan. Most arrive as a finished shot from someone else's film, with their
colours, fonts, timing and camera. **Take the mechanism, never the look.** Used as they are, they
read as the stock Remotion style viewers already recognise.

Every file type-checks and renders, and the same frame rendered twice is identical (tested on
Remotion 4.0.529).

## Contents

- Using a part
- snapcn
- Remocn
- HyperFrames
- Written for this skill, and Remotion's own packages
- Motion rules that come with the parts

## Using a part

1. Copy the folder you need (for example `parts/snapcn/`) into the film's `src/parts/`. The
   pieces import each other by relative path, so keep a folder together, `LICENSE` included.
2. Install what it needs, every `@remotion/*` package at the same exact version as `remotion`
   (ask before installing, as for any install):
   - `snapcn/`: `@remotion/google-fonts` and `culori`, plus `@types/culori` for `npm run check`.
   - `remocn/` and `hyperframes/`: nothing beyond `remotion`.
   - `remotion/arc-pointer.tsx`: `@remotion/mac-cursors`. `remotion/whip.tsx`: nothing.
3. Three passes before it goes in a cut:
   - **Strip the look.** Pass the product's colours through the `theme` prop and its font through
     `fontFamily`; take radii, borders and easing from the product's real CSS
     (`references/real-ui.md`). The snapcn pieces load Inter from Google Fonts at render; swap it for the
     brand font the film already loads.
   - **Put it on the film's clock.** Mount it in a `<Sequence from={...}>` at its beat. Timings
     are fixed inside each file: cut what the beat doesn't need, set `speed`, or lift only the
     helper functions.
   - **Render-test it.** A still in the middle of each beat and on both sides of each cut
     (`scripts/stills.mjs`). Render one frame twice and compare: the files must match.
4. Real screens win. When the product has recordings or design files, the part supplies only the
   motion around them (`ScreenRecording` takes the real capture).

## snapcn

MIT, Copyright (c) 2026 Sri Nath. https://github.com/shadcn-labs/snapcn, commit `9c57e1b`,
fetched from `https://snapcn.dev/r/<name>.json`. Changes: import paths, and dash characters in
comments and strings replaced with hyphens; each file says so in its header. The same URL pattern
returns any free item's source with no account (Pro items return an error).

- `screen-recording.tsx` (`ScreenRecording`): a real capture, video or screenshot, with the
  browser and OS chrome cropped off (`crop`) and a keyframed camera push onto the detail. `src` is
  served from `public/`. The best fit for real screens.
- `cursor-track.tsx` (`CursorTrack`): a desktop pointer travelling a `path` of waypoints, with
  click rings, wrapped around any scene as `children`. Its moves are straight lines: curve them,
  or use `ArcPointer` below.
- `button-press.tsx` (`ButtonPress`): hover, press, a spinner, a drawn tick ("Deploying..." to
  "Deployed"), 126 frames.
- `click-type.tsx` (`ClickType`): the pointer clicks a field and a prompt types itself.
- `agent-steps.tsx` (`AgentSteps`): an agent's steps between the ask and the result ("Searched...",
  "Rendering...", a tick).
- `answer-stream.tsx` (`AnswerStream`): a question sent, then an answer born word by word.
- `answer-highlight.tsx` (`AnswerHighlight`): an answer writes itself, then a selection drags onto
  the one line that matters.
- `terminal-simulator.tsx` (`TerminalSimulator`): commands, logs, success and error lines in
  chunked bursts with an instant scroll. Its camera always flies (headline, install panel,
  terminal) and still lands at 1.5x with `zoom={false}`; `intro={null}` and `command={null}` skip
  the first two stops. For a plain terminal window, keep its exported helpers
  (`computeLineStarts`, `chunkedReveal`, `computeScrollRows`, `commandSpans`) and draw the window
  yourself.
- `laptop-frame.tsx` (`LaptopFrame`): a drawn laptop that tilts in; mount a `ScreenRecording`
  inside it.
- `lib/`, `caret.tsx`, `input-style.ts`: the shared core (colour mixing, typewriter, theme).
  `input-style.ts` is snapcn's Tailwind `input` trimmed to the one helper the scenes use.

Left out on purpose: their captions and lockups, lookalikes of other companies' apps, the two
heavy 400-frame set pieces (`prompt-send`, `search-typing`), and anything that loads images from
their server.

## Remocn

MIT, Copyright (c) 2026 Remocn. https://github.com/Remocn/remocn, commit `e99d3c1`. About 830
Remotion pieces with tests that fail on clock time or unseeded randomness. Their fonts are named
through CSS variables (`--font-geist-*`), which a render doesn't have: they fall back to system
fonts until you set the film's own.

- `code-morph.tsx` (`CodeMorph`): a code window whose code rewrites itself between `steps`
  (`{ at: frame, code }`): kept tokens slide to their new place, removed ones fade, new ones
  arrive, with line numbers, a filename tab and a dark or light `theme`. Its default shows a
  `useEffect` fetch turning into `useSWR`; pass the product's real before and after code.
- `animated-bar-chart.tsx` (`AnimatedBarChart`): bars spring up one after another. One change
  here, marked in the file: the bars dipped below the baseline while growing; now they grow from it.
- `animated-line-chart.tsx` (`AnimatedLineChart`): a line that draws itself over a grid, with a
  dot riding its head.
- No counters on purpose: rolling-digit counters smear under motion blur. Land whole numbers with
  a small scale kick instead.
- More: `https://raw.githubusercontent.com/Remocn/remocn/main/registry-artifacts/<name>.json`
  holds any piece's source. Skip the ones that copy other companies' apps (`claude-chat`,
  `chat-gpt`, `v0`) and the four built on its gradient engine (`glow-born-card`,
  `tile-snake-loader`, `word-pullback`, `beam-sweep`), which keeps its own clock.

## HyperFrames

Apache-2.0, HeyGen. https://github.com/heygen-com/hyperframes, commit `de2d21a`. Its blocks are
HTML with a paused GSAP timeline; this one is ported to Remotion by hand, with the changes listed
in the file header (the licence asks for that).

- `mac-notification.tsx` (`MacNotification`): a macOS banner that slides in from the top-right
  corner and out again. `appName`, `title`, `body`, `time`, `icon` (pass the app's real icon),
  `enterAt` and `exitAt` in seconds (`exitAt={null}` keeps it up), `scale` (1 is real size at
  1080p, 380 px wide, too small for a film: use 2 or more, or push the camera in).

## Written for this skill, and Remotion's own packages

- `remotion/arc-pointer.tsx` (`ArcPointer`, MIT): a real macOS pointer from
  `@remotion/mac-cursors` that travels on arcs between points (`moves`: `at`, `to`, `frames`,
  `click`, `cursor`), dips on each click, and switches to the hand or the text cursor per leg.
  `clickFramesOf(moves)` returns the click frames for placing click sounds in the mix. Prefer it
  to snapcn's straight-line `CursorTrack`.
- `remotion/whip.tsx` (`Whip`, MIT, no installs): a whip pan between two scenes; both move
  together and an SVG blur runs along the move, peaking mid-whip. `at`, `frames` (12 to 18),
  `blur`, `direction`, `from`, `to`.
- `@remotion/rough-notation`: a hand-drawn `Circle`, `Underline`, `Box`, `Highlight`,
  `StrikeThrough` or `Bracket` around any element, drawn by a 0 to 1 `progress`. Good for pointing
  at one detail on a real screen. Its default `seed` is fixed, so renders repeat.
- `@remotion/transitions`: scene changes in a `<TransitionSeries>`. Use only `slide`, `wipe`,
  `iris`, `fade`, `clockWipe` and `flip`. The other twelve (`blurSlide`, `zoomBlur`, `dissolve`,
  `crossZoom`, `crosswarp`, `dreamyZoom`, `filmBurn`, `linearBlur`, `ripple`, `swap`, `zoomInOut`,
  `bookFlip`) redraw the scene through Chrome's experimental HTML-in-canvas: on a busy desktop
  scene, `blurSlide` dropped the Dock, the pointer and half the menu bar for the whole scene, not
  just the cut, while a two-word test scene looked fine. Skip `pushCut` too (a near-white flash at
  the cut by default). For a whip, use `remotion/whip.tsx`.
- `@remotion/sfx`: sound links on remotion.media. Only these are CC0: `mouseClick`, `whoosh`,
  `whip`, `uiSwitch`, `pageTurn`, `shutterModern`. The rest have no clear licence: skip them.
  Download the file into the film's sound folder and place it with video-core's `mix.py`; the
  picture renders muted.

These packages sit under Remotion's own licence, like Remotion itself: free for individuals and
companies of up to 3 people, a company licence beyond that.

## Motion rules that come with the parts

From snapcn's motion notes (`motion-principles.md`, MIT):

- One focal action per beat.
- Siblings stagger 3 to 6 frames, never all on one frame.
- A wind-up of 1 to 3 frames, and never more than 110 % scale.
- Ease out on entrances; linear only for a constant drift.
- A pointer travels on an arc, never a straight diagonal.
