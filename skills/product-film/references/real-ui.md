# Real UI: the product's own screens, never a lookalike

A product film lives or dies on its screens. The person who built the app spots a close copy in
one frame, and to them it reads "vibe coded". This guide covers how to get the real screens into
the film: ask for them, stage the real app, turn a rendered page into a component, or rebuild it
from its own CSS.

## Contents

- Ask first
- Never drawn by an AI model
- Four routes, best first
- Staging the real app in Playwright
- A rendered page as a component (dom2tsx.py)
- Rebuilding from the product's CSS
- Showing the product
- Gotchas when drawing UI in Remotion

## Ask first

In the first message, ask for the real screens, in this order of preference:

1. The design file (Figma) or a design canvas exported as HTML.
2. Screen recordings or screenshots of the shipped app, at the highest scale the device allows.
3. A URL or a local build whose pages you can open and stage.
4. The app's repo, for its CSS (colours, radii, shadows, font sizes, easing curves) and for
   behaviour the designs don't show.

Code on a branch can lag the shipped app. If the screens you can reach differ from what users
see, say so and ask which one the film shows.

If the product has no UI yet (pre-launch), say so in the plan, build a simple stand-in from the
brand or make the film typographic, mark it as a stand-in in `DIRECTION.md`, and invent no
features.

## Never drawn by an AI model

Image and video models garble UI, text and logos. Never use them for the product's screens, a
button, a wordmark or any line the viewer must read. AI video is for atmosphere only (weather, a
texture, a blurred world behind the product), and only when the plan says so.

## Four routes, best first

| Route | When | Tool |
| --- | --- | --- |
| Stage the real app | The product's pages run in a browser or a test harness | Playwright (ask before installing) |
| Dump a rendered page to TSX | A design canvas or web page you can open, and you need to animate inside it | `scripts/dom2tsx.py` |
| Rebuild from CSS | Native apps, or screens that must change state on the beat | React components in the film |
| A real capture with a camera push | Recordings exist and the motion is in the app itself | `parts/snapcn/screen-recording.tsx` |

Mixing routes is normal: staged stills for most beats, one rebuilt element (the button the
pointer clicks) where the film needs control.

## Staging the real app in Playwright

When the product's own pages run in a browser or in a test harness, capture them as they are and
stage the harness as the film's machine, without touching the app's code.

- Capture in Playwright's WebKit at `deviceScaleFactor: 3`, so camera pushes stay sharp.
- Set the clock to the one the film shows with `page.clock.install({ time })`, so greetings,
  timestamps and the menu bar agree (9:41 is the classic).
- Answer the app's backend from an init script. A desktop app built on a web view talks to its
  native side through a bridge object (Tauri: `window.__TAURI__`), and its test harness assigns a
  stand-in for it in the browser. A setter on that object can wrap its `invoke` and answer with the
  name, the counts and the history the story needs.
- Put away every one-time card first (What's new, onboarding tips, banners): learn their storage
  keys from the app's own modules, set them, then reload.
- Keep each screen's text different. The same sample line in three places reads as a demo.

A sketch (adapt the URL, the storage keys and the bridge to the app):

```js
import { webkit } from "playwright";

const browser = await webkit.launch();
const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 3 });
await page.clock.install({ time: new Date("2026-03-02T09:41:00") });
await page.addInitScript(() => {
  localStorage.setItem("whats-new-seen", "3.2.0"); // the app's own key for its one-time card
  const answers = { get_profile: { name: "Maya" }, note_count: 128 };
  let bridge;
  Object.defineProperty(window, "__TAURI__", {
    configurable: true,
    get: () => bridge,
    set: (value) => {
      const core = value.core ?? value;
      const real = core.invoke.bind(core);
      core.invoke = (cmd, args) => (cmd in answers ? Promise.resolve(answers[cmd]) : real(cmd, args));
      bridge = value;
    },
  });
});
await page.goto("http://localhost:5173/");
await page.screenshot({ path: "public/screens/home.png" });
await browser.close();
```

Capture one screenshot per state the film shows, then animate between them in the film (pushes,
sheets, a pointer), or rebuild the one element that must move.

## A rendered page as a component (dom2tsx.py)

For a design canvas exported as HTML, or any page that renders in a browser:

```bash
python3 -m http.server 8766 --directory refs/screens &
"$CHROME" --headless --virtual-time-budget=5000 --dump-dom http://127.0.0.1:8766/board.html > dump/board.html
python3 -I "$PF/scripts/dom2tsx.py" dump/board.html Board > src/ui/real/board.tsx
```

Run it from the film's folder. `$PF` is this skill's folder; `$CHROME` is the headless shell
Remotion ships in `node_modules/.remotion/chrome-headless-shell/`.
`dom2tsx.py` keeps the markup and every inline style, so the screen is exact; `<img>` becomes
Remotion's `<Img>`. Then:

1. Cut it down to what the film shows and give it the film's content.
2. Render your component and the original side by side and compare them before wiring it in.
3. Draw phone screens at the phone's logical size (393 x 852); many design layouts are fluid at
   390 x 844.
4. Load the app's own font, before any frame renders.

## Rebuilding from the product's CSS

- Build components state by state, from the product's own CSS: colours, radii, shadows, font
  sizes. Include every state the real app has, down to the small ones a user would notice missing
  (hover, pressed, loading, the empty state).
- Read the app's code for behaviour the designs don't show (a Send button that becomes Stop while
  an answer streams). A streamed answer grows line by line, as a real chat does.
- Real answers beat written ones: run the request through the product (or its API) and show the
  real output. Reword the request until the answer fits; never edit the answer.
- **The product's own motion first.** Lift its easing curves from the CSS, its transitions, its
  sounds (a WebAudio sound can be rebuilt in numpy). Generic moves (a white flash, pop-out cards,
  titles beside a phone) are what viewers read as AI-made.

## Showing the product

- **In fragments:** the button, the window, the line of text, the result. One window or one
  element at a time, large. Never a full-screen tour.
- **Big:** the hero element fills 50 to 70 % of the frame width. A small card centred on a big
  stage reads as a slide; push the camera in until it fills the frame.
- **Ground:** dark UI on a dark stage; a light app on a soft wallpaper.
- **Other apps by their real icons.** On macOS, read an app's icon from its bundle (`NSWorkspace`);
  for phone and web apps, Simple Icons glyphs (CC0) on each brand's own tile colour.
- **"Works with everything"** reads best as an integration orbit: the apps' real icons on rings
  around the product, items travelling the lines in on the beat, everything spiralling into the
  product on a bar line. About 2 s.
- **Phone details that sell it:** a status bar and home indicator above the screens, the phone's
  own moves (a push from the right with the old screen sliding 30 % left, a sheet from the bottom
  over a dim), the clock matching the story (2:04 for a 2 AM moment).
- **Draw your own phone** unless the app is Apple-only: Apple's bezel licence covers apps for
  Apple platforms only.

## Gotchas when drawing UI in Remotion

- A new text container inherits nothing: set the colour, or you get black text on black.
- Use Remotion's `<Img>`, not a raw `<img>` or HTML set with `dangerouslySetInnerHTML`: only
  `<Img>` holds the frame until the picture has loaded.
- Screens drawn with `zIndex` layers cover a status bar that has none: give the status bar a
  higher one.
- A black shape on a dark background disappears (a notch, a black pill). Put a soft light behind
  it: a wide, low radial glow drawn under it, about 0.3 white.
- Two stacked layers faded out together show through each other mid-fade. Unmount the covered
  layer as soon as it is fully hidden.
- A colour change by blending a fill over dark glass (black to orange) passes through brown. Go
  through white: black, a milky flash, then the colour, each step about 0.1 s.
- Glass over a bright band of its background looks busy; over pure black it looks flat. Offset the
  background per scene so the subject sits on mid-dark, and check it in stills first.
- On an 8 GB machine, 4K art can fail to decode mid-render: use card-size copies (about 1600 px).
