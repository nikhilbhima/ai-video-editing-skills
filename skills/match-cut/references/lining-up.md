# Lining them up

`scripts/shapelock.py` moves and scales every picture so its circle sits at the frame's centre at
one radius: 30% of the width, 324 px on a 1080 frame. A hard cut then keeps the circle and changes
everything around it.

## Contents

- Running it
- The items file
- Photo modes
- Cut-out mode
- Wide copies for the spin
- When a picture fails
- A push into a feature
- The brand's circle from an SVG
- A product's own element

## Running it

OpenCV is only needed here, so run it through uv (nothing is installed):

```bash
uv run --with opencv-python-headless --with numpy --with pillow \
  python3 scripts/shapelock.py items.json film/aligned/
```

It writes, for every picture that lines up:

- `film/aligned/<name>.jpg`: the frame-size copy (1080 x 1080).
- `film/aligned/wide/<name>.jpg`: a 1536 x 1536 copy with the circle at the same radius, big enough
  to turn without corners showing. The render uses these.
- `film/aligned/shapelock.json`: status, method, scale and sharpness per picture.
- `film/aligned/_sheet.jpg`: every result with a red ring where each circle should sit.

Look at the sheet yourself before you show it. Every rim must sit on the red ring. A rim inside or
outside it means the detector found a different edge: fix that picture (a hint, a crop, `refine`,
another mode) or drop it.

Options: `--size 1080`, `--radius 324` (default 30% of `--size`), `--wide 1536` (0 = off),
`--max-up 1.6` (refuse to enlarge a picture more than this: it goes soft), `--ground "#000000"`
(the cut-out mode's ground), `--mode` (the mode for every picture without its own).

## The items file

A JSON list; only `src` is required. Any other key (a date, a credit) is carried into the report.

```json
[{"src": "sources/cma/cma_100001.jpg", "name": "01-cart-wheel"},
 {"src": "sources/cma/cma_100002.jpg", "split": "L", "mode": "cutout"},
 {"src": "sources/nasa/nasa_eclipse.jpg", "mode": "eclipse"},
 {"src": "sources/wikimedia/eye.jpg", "mode": "iris", "hint": [0.52, 0.47, 0.18]},
 {"src": "sources/met/met_200002.jpg", "crop": [0, 0, 1, 0.9], "refine": true}]
```

- `split`: `"L"` or `"R"`, take that half (a museum photo of both faces of a medal).
- `crop`: `[x0, y0, x1, y1]` as fractions, to drop rulers, colour bars and labels.
- `hint`: `[cx, cy, r]` as fractions of the width (cx, r) and height (cy), a rough circle to search
  near. Needed for `iris` and `manual`.
- `refine`: snap to the strongest rim nearby (sharp metal edges beat soft drop shadows).
- `thr`: the backdrop threshold (0 to 255) when `auto` picks the wrong edge.

Name pictures with a number first (`01-`, `02-`) so their order is visible on the sheet. You can
also pass a folder or a glob instead of a JSON file, with `--mode` for all of them.

## Photo modes

Photo modes keep the world around the circle: an eclipse's corona, a plate on its table, a clock on
its wall.

- `auto` (default): on a plain museum backdrop it thresholds the object against the backdrop and
  fits the main disc; otherwise it uses OpenCV's HoughCircles and keeps the ring with the strongest
  edge.
- `threshold`: force the backdrop threshold (with `thr` if needed).
- `eclipse`: finds the dark disc inside a bright corona.
- `iris`: an iris from a rough `hint`. It scores only the side arcs, because eyelids hide the top
  and bottom.
- `manual`: the `hint` is the circle. Use it for any shape the detector cannot see.

On a plain backdrop the object is kept and the rest is replaced with a smooth copy of the real
backdrop, which removes colour bars, rulers, a second object and labels. On a busy backdrop no
pixels are ever invented: if the frame would need pixels outside the photo, it fails as "overflow".

## Cut-out mode

`--mode cutout` (or `"mode": "cutout"` on one item) cuts the object out with Apple Vision
(`../video-core/scripts/objcut.swift`, macOS 14+) and puts it on one plain ground, sized by its
area with any holes filled, so a spoked wheel sizes by its rim.

Use it for a family of one kind of object:

- Hand-made objects are not perfectly round, and the cut-out sizes them by area, so they all sit
  at the same size.
- An object that fills its whole photo breaks circle detection but cuts out cleanly (the photo is
  padded before the cut).
- One ground for the whole run: nothing flickers between shots but the object.

Pick the ground with the user (`--ground "#0a0806"` for a warm black). Use the same colour as the
render's ground.

## Wide copies for the spin

All pictures turn together as one wheel (`references/render.md`). A 1080 frame turned 45 degrees
needs 1,528 px of picture across, so `--wide 1536` makes copies that never show a corner. A photo
on a busy backdrop needs real picture that far out; when it has none, the report says so (`"wide":
"no: ..."`) and that picture cannot spin. Photos on a plain backdrop and cut-outs always can.

## When a picture fails

| Status | Do this |
|---|---|
| `no circle found` | Add a `hint`, crop away clutter, or try `cutout`. |
| `overflow ... on a busy backdrop` | Find a wider photo, or use `cutout`. Never let it smear. |
| `would enlarge 2.10x (over --max-up 1.6)` | The circle is too small in the photo. Find a bigger original. |
| `cutout failed` | Vision found no object. Crop closer, or use a photo mode. |
| Ring off the red ring on the sheet | Add `refine`, a `hint` or a `thr`, then re-run that item. |

Fixing one item: put it alone in a small JSON file, run `shapelock.py` on it into a scratch folder,
check it, then copy its two images (`<name>.jpg` and `wide/<name>.jpg`) into `film/aligned/`. Do not
run one item into `film/aligned/` itself: `shapelock.json` and the sheet would then hold only that
item.

## A push into a feature

To push into a pupil until it is the size the iris was (so the next circle takes its place), do not
enlarge the 1536 copy: at 2.7 times it goes soft. Line that picture up again at the push's end size
and shrink it instead. For a 2.7x push, 1536 and 324 times 2.7:

```bash
uv run --with opencv-python-headless --with numpy --with pillow \
  python3 scripts/shapelock.py eye.json film/aligned/push/ --size 4147 --radius 875 --wide 0
```

Then animate its scale from 1 / 2.7 (0.37) up to 1.0 in the render. If it refuses with "would
enlarge", the original is too small for that push: push less, or find a bigger photo.

## The brand's circle from an SVG

Render the SVG on a transparent ground at 1,400 px with any Chrome or Chromium in headless mode.
Make `logo.html` with the SVG centred at 1400 x 1400 and `background: transparent`, then:

```bash
"$CHROME" --headless --hide-scrollbars --user-data-dir="$PWD/.chrome" \
  --disable-gpu --default-background-color=00000000 --window-size=1400,1400 \
  --screenshot="$PWD/logo.png" "file://$PWD/logo.html"
```

`$CHROME` is the browser's binary (on macOS, `/Applications/Google Chrome.app/Contents/MacOS/Google
Chrome`). Then line `logo.png` up like any picture, named `brand`; its transparent ground lands on
black, and the threshold mode finds a round mark on it. For a coloured ground, put the colour in
the HTML instead of transparent. macOS Quick Look (`qlmanage`) gives a small icon on white, so do
not use it.

## A product's own element

If the last circle is a live part of a product (a button, a dial, a level meter), rebuild it from
its code, not by eye: render it in a headless browser at 10 times scale, as above, and line it up
like the logo. If it reacts to sound in the product, drive it in the film from the music's low end
(under 180 Hz) with the product's own attack and release times.
