---
name: product-film
description: Use when someone wants a launch film, product video, feature video, promo, trailer, teaser, app or SaaS launch animation, redesign or new look film, site hero loop, B2B product animation or a "starter pack" launch film for X, LinkedIn or Product Hunt. Builds a motion-graphics film in code from the product's real screens, cut to measured music. Not for a screen recording of a real run (screen-demo) or clips cut from a talk (talk-clips).
license: MIT
compatibility: Needs the video-core skill, Node 22+, ffmpeg and Python 3.10+ with numpy. Remotion renders on macOS 15+, Linux (glibc 2.35+) or Windows x64; HyperFrames is the alternative engine. Playwright only for staging the product's real pages.
metadata:
  kind: "style"
  engine: "remotion"
  status: "ready"
  preview: "https://github.com/nikhilbhima/ai-video-editing-skills/releases/download/examples/product-launch.mp4"
  example: "https://github.com/nikhilbhima/ai-video-editing-skills/blob/main/examples/README.md#product-film"
  learned-from: "Titouan Gillet's Vessla.ai film (B2B look); LORE x Unfair.so's launch film (starter pack); Miles Holden's Sketch to Game Night reel (UI story); snapcn's motion notes; the rest original"
  author: "nikhilbhima"
---

# Product film

A motion-graphics film for a product, app or feature launch, written as code: the product's real
screens, type that lands on the beat, a drop, an end card, all cut to music that was generated
(or picked) and then measured. Ten looks live in `looks/`: product launch, hype trailer, quote film,
feature reel, site loop, B2B product animation, starter pack, UI story, one day and year wrapped. Not for a recorded run of real software
(`screen-demo`) or a clip from existing footage (`talk-clips`).

The engine is Remotion by default: it gives true motion blur, rebuilt UI and text that lands on a
voice. Remotion is free for individuals and companies of up to 3 people and needs a company
licence beyond that. HyperFrames (Apache-2.0, HTML and GSAP) is the alternative, and the better
pick when the product is a web app whose real HTML and CSS can be reused.

## Before you start

Read `../video-core/SKILL.md` first. It holds the rules every style follows (ask before installing
or spending, true facts only, check every cut, never post for the user), the plan, the sound and
the finish. If `video-core` is not installed next to this skill, stop and tell the user to run:

```
npx skills add nikhilbhima/ai-video-editing-skills --skill video-core
```

All paths below are relative to this skill's folder: `scripts/`, `looks/`, `parts/`, `starter/`
and `references/` are this skill's own; `../video-core/` holds the shared tools and guides. For
Remotion's API, Remotion's own agent skills are good (`npx skills add remotion-dev/skills`).

## What you need from the user

Ask in one short message, with a default for each (the full interview is
`../video-core/references/interview.md`):

- **The real screens.** The design file or canvas, screen recordings of the shipped app, or a URL
  you may stage. Ask first, before anything is built. Default: stage the live site or app
  (`references/real-ui.md`). Never AI-drawn UI.
- **Who it is for.** One person, their biggest worry, how the product answers it
  (`../video-core/references/craft.md`, The viewer first). Default: write it from the site and
  confirm it in the plan.
- **Where it plays.** X with sound (default: 30 to 35 s, 1920 x 1080 at 30 fps), a muted site hero
  (site loop), LinkedIn or a sales deck (B2B), a vertical cut (a second composition at
  1080 x 1920, never a crop).
- **The facts.** Every number and claim on screen, each with its source. Default: only what the
  site and docs state.
- **The brand.** Font files, the logo as SVG, colours and easing from the product's CSS, its own
  sounds. Default: read them from the site and the code (`../video-core/references/research.md`,
  Reading the product).
- **A film they love.** Study it (`../video-core/references/research.md`, Studying a reference
  film) and match it to a look below, or treat it as a new look.

## Pick a look

Pick from the product's proof (one gesture, a value, a list of uses, daily pains, a world everyone
knows), where it plays and what assets exist. Open the look's file, then design a fresh film in it.

| Look | Fits when | Length | Tempo and music | Drop |
| --- | --- | --- | --- | --- |
| [Product launch](looks/product-launch.md) | One gesture, one transformation, 3 to 5 real uses | 40 to 45 s (30 to 35 s for X) | 120 BPM, upbeat electronic | about 8 s |
| [Hype trailer](looks/hype-trailer.md) | A big launch or a partner's launch; numbers that tell the upgrade | 30 to 40 s | dark, epic score; one upgrade per 2 bars | about 14 s, after a real silence |
| [Quote film](looks/quote-film.md) | A value the product stands for, carried by a real voice | 45 to 50 s | a quiet bed under the voice, a score from the drop | the name at about 12 s |
| [Feature reel](looks/feature-reel.md) | One feature or a set of shortcuts, shown in real use | 15 to 30 s each | about 120 BPM | the key at 0 s, first use by 2 s |
| [Site loop](looks/site-loop.md) | A muted site hero that runs forever | about 40 s, whole bars | music optional | none: the seam matters |
| [B2B product animation](looks/b2b-product-animation.md) | A business tool whose buyer feels the pain daily; watched muted | about 60 s | 100 BPM, a quiet bed at about -25 LUFS, no voice | music at 5.4 s, logo at 22.7 s |
| [Starter pack](looks/starter-pack.md) | A product in a world everyone has pictures for; an online crowd in on the joke | 30 to 35 s | a hard beat around 145 BPM, no voice | 13 to 14 s |
| [UI story](looks/ui-story.md) | A new look, theme or redesign; the change is visual; watched muted | about 20 s | 120 BPM glassy pop, no voice | the colour change at 14 s, after a silent beat |
| [One day](looks/one-day.md) | A tool that lives in every app; warmth over features; watched with sound | about 35 s | a real song about 115 BPM, no effects | the payoff line on the lyric at about 22 s |
| [Year wrapped](looks/year-wrapped.md) | A brand's year: milestones, numbers, launches, one honest twist; also a swipe post | about 70 s, 9 to 13 cards | 120 BPM, a drop, a break, a hit | the numbers on the drop at 16 s |

Short forms live in `looks/product-launch.md`: a teaser (8 to 15 s, drop at a third), a brand ad
(8 to 15 s, one object, one twist, one line, no UI) and the keynote look built in HyperFrames
(about 45 s).

When the look itself is the open question, show it instead of describing it: render one 2 s beat
of the product in three or four looks and let the user pick from frames, not adjectives.

## The shape

Every look shares this spine; each look's file has its own beat-by-beat seconds.

- The first 2 s: motion or a strong line, never a logo. Frame 0 works as the thumbnail.
- The drop lands by 10 to 14 s, or about a third of the way in for films under 30 s. Before it, one
  unbroken build; after it, one idea per bar or two.
- Text lands faster than a voice would say it, then holds at least 1.5 s (2 s or more for a
  sentence over 8 words). Every payoff holds 1.5 s before the next cut.
- Each feature gets 3 to 10 s with its result shown in a real app.
- On X: the name once (at the drop or the lockup, never both), the product in 3 or 4 beats of
  about 8 s in all, the sign-off 3 s. Nothing over 60 s.
- The end card holds at least 2 s on the music's tail: icon, wordmark, one line, the URL. The
  final hit lands on the music's last chord.

## Steps

1. **Start the core flow.** Machine check (`node ../video-core/scripts/doctor.mjs`), then the
   interview above. The full flow is `../video-core/references/workflow.md`.
2. **Get the real screens** (`references/real-ui.md`). If the product has no UI yet, say so and
   plan a stand-in from the brand or a typographic film.
3. **Pick the look, then pitch** two or three ideas in it, one sentence each. Each says how it
   would be made and what costs money. Wait for a pick.
4. **Plan** with the plan message in `../video-core/references/workflow.md`: the beats with the
   look's seconds, the look, the engine (and the Remotion licence line when it applies), every
   tool with its cost. Wait for a yes.
5. **Set up** only what was approved: copy `starter/` into the film's folder, `git init`,
   `npm install` (about 450 MB; it was in the plan). Fill `src/brand.ts` from the product's CSS and
   put the brand font in `public/fonts`. For HyperFrames, follow the engine guide in
   `../video-core/references/engines.md` instead.
6. **Write `DIRECTION.md`:** every beat with its second, what is on screen, the sound, and the
   source of each fact (template in `../video-core/references/workflow.md`).
7. **Music first, then voice** (`../video-core/references/sound.md`). Generate takes, measure them
   with `../video-core/scripts/beatgrid.py` and `onsets.py`, let the user pick by ear, re-cut the
   pick with `recut.py` so its hits land on the story. Write every time into
   `src/data/timeline.json`; voice word times go to `src/data/voice.json` via `voicedata.py`.
8. **Build the screens** by one of four routes (`references/real-ui.md`): staged captures,
   `scripts/dom2tsx.py`, components rebuilt from the product's CSS, or a real recording under a
   camera push. Borrowed shots (pointer, terminal, streamed answer, charts, notification, whip):
   `references/parts.md`, restyled to the product.
9. **Build the beats** in the look's order. One visual idea per beat; a hard cut between two states
   of one object; whip pans with `parts/remotion/whip.tsx`.
10. **Check like a viewer** before the user sees anything: stills at every beat and on both sides
    of every cut with this skill's `scripts/stills.mjs` (run it from the film's folder:
    `node <this skill>/scripts/stills.mjs Film out/stills 0.5 3 8.2`), a contact sheet with
    `../video-core/scripts/sheet.py`, the motion check with `../video-core/scripts/motionqa.py`,
    then the numbers below. Fix, re-check.
11. **Mix, master, deliver** (`../video-core/references/finish.md`): `mix.py`, render the picture
    with `--muted`, `master.py --audio mix.wav`, `deliver.py`. Show the cut, take notes
    (`../video-core/references/notes.md`), make the next cut. Commit each cut in the film's own git.

## Keep and change

- **Keep:** the product's real screens, one clock file for picture and sound, the look's length,
  tempo and drop, the product in fragments (the button, the window, the result), hard cuts between
  states, the end card hold.
- **Change:** the words, colours, font and motion (all from the product's own CSS and site), the
  music, the uses and their order, and the look itself when the product's proof calls for another.

## Checks

On top of the core finish checks (`../video-core/references/finish.md`):

- The hero element fills 50 to 70 % of the frame width. Titles 96 to 160 px at 1080p; nothing that
  must be read under 48 px. Stills scaled to 400 px wide still read.
- Grain between 3.5 and 6 %. No black or empty frame between beats.
- The drop lands within one frame of its measured hit, at the look's second.
- Every sound effect peaks one frame after its picture event (a click, a card landing).
- Every `remotion` and `@remotion/*` package is on the same exact version. One frame rendered twice
  gives identical files.
- Every screen matches the shipped product. Each screen's text is different.
- Fail the cut if it has any of these: UI that is close to the app but not the app; AI-drawn UI,
  text or logos; a raw screen tour; a slide-deck intro of centred lines fading in and out; pop-out
  cards, titles beside a phone or a white flash between scenes; the same demo dressed up several
  ways; spec labels (model ids in boxes) where a number with a story belongs; counters that roll
  like an odometer; a cross-fade between two states of one object; a section added mid-film
  without whole bars.

## Known limits

- Remotion needs a company licence for companies of 4 or more people. The HyperFrames path has
  fewer ready parts: everything in `parts/` is a Remotion component.
- `@remotion/transitions`' canvas presentations (`blurSlide`, `zoomBlur`, `dissolve` and nine more)
  silently drop parts of a busy scene. Use `slide`, `wipe`, `iris`, `fade`, `clockWipe`, `flip` or
  `parts/remotion/whip.tsx` (`references/parts.md`).
- `CameraMotionBlur` renders discrete copies: a fast-expanding ring inside it shows as six rings.
- AI video is for atmosphere only, never UI, text or logos.
- A physical product is shown from photos or a few rendered stills animated in 2D, not a full 3D
  animation.
- Staging a desktop app's real pages needs a test harness that runs them in a browser.
- On an 8 GB machine, render with `--concurrency=2` to `4`, close the browser, and use art at
  about 1600 px.

## Learn more

- `looks/*.md`: the ten looks, each with its shape in seconds, craft, keep and change, a worked
  case and its credit. `looks/*.beatmap.json`: the measured numbers of the two studied films.
- `references/real-ui.md`: getting the product's real screens in: staging pages in Playwright,
  `dom2tsx.py`, rebuilding from CSS, showing the product, UI gotchas.
- `references/parts.md`: the borrowed open-source shots in `parts/`, their licences and how to
  restyle them.
- `starter/README.md`: the starter Remotion project (one clock, words on the voice, a drop, an end
  card).
- `scripts/stills.mjs`: stills of a composition at chosen seconds from one bundle.
  `scripts/dom2tsx.py`: a rendered page as a React component.
