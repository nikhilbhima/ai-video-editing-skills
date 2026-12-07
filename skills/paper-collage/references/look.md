# The paper look

What makes a frame read as paper on a table, with the numbers. Sizes are for a 1080 px short side
(1920x1080 or 1080x1920); scale them with the frame. Every piece of paper here can be made with
`scripts/paper.py` (sourcing.md, Making the pieces).

## Contents

- Pick one look per film
- Paper and grain
- Cut-outs
- Shadows
- Type
- Labels, highlights and marks
- Map cards
- Chart cards
- Composition
- Two frames from one layout

## Pick one look per film

| Look | Ground | Ink | Accent | Photo tone | Fits |
| --- | --- | --- | --- | --- | --- |
| Archive paper (default) | cream `#EFE8DA`, fibre grain, a faint dot grid | `#1E1A16` | red `#C8382D`; mustard `#E3B23C` at most twice a film | `mono` or `sepia` | history, places, inventions, a city |
| White editorial | warm white `#FBFAF8` or `#F4F1EA`, a faint square grid | `#1A1A1A` | yellow `#FFE619` for highlights, process blue `#66CFFF` for fills | `mono` | a modern question, data, a how-it-works |
| Dark newsprint | a period newspaper page toned down to 30 to 40% brightness, or `#1C1A17` | cream `#F3EBD3` | red `#E5483B` as a torn disc behind the subject | `mono` with contrast | a dramatic opener, a vertical reel |

- One accent colour carries meaning: the thing the film is about, the route, the one bar that
  matters. A second colour appears only as small paper scraps.
- In the white editorial look, small text in blue must be `#3E87A8` or darker to read on white.
- Show the user one still in the chosen look before building anything (SKILL.md, Steps).

## Paper and grain

- **Ground:** `python3 scripts/paper.py ground ground.png --size 1920x1080 --color "#EFE8DA" --grid dots`.
  Fibre grain 4 to 6%, soft blotches about 2.5%, a 6% vignette. Dot grid: 36 px pitch, 1.6 px dots
  at 16%. Square grid: 36 px, 1 px lines at 7%.
- The ground texture is printed on the ground: it moves with the ground layer when the camera moves.
  Never slide a texture overlay across the frame; it reads as a dirty lens.
- **Screen grain:** one fine grain layer fixed to the screen, 3 to 5% opacity, multiply, changing on
  the element clock (motion.md). On the dark newsprint look, up to 16%.
- Every printed thing (strips, chart cards, map cards) gets the same fibre grain as the ground, so
  the set reads as one material. paper.py does this by default (`--grain 0.06`).

## Cut-outs

- **Real photographs only,** toned as one set: all `mono` or all `sepia`. Colour is kept for one
  thing on purpose (the red bicycle in a grey street), never at random.
- **Paper margin:** 6 to 10 px of paper around the subject on screen. paper.py takes px in the
  source: border = 8 x (piece width in px / width on screen). Make a piece at 1.5x its largest
  on-screen size, so a 600 px wide piece gets `--width 900 --border 12`.
- **Edge:** `cut` (hand-cut with scissors) for people and objects, `torn` for photos, strips and
  bands, `clean` only in the white editorial look. Torn edges show a pale paper core 2.5 to 5.5 px
  wide; paper.py draws it.
- **Outline:** on a white ground, a 1 to 1.5 px dark line on the outer edge separates the margin from
  the ground (`--outline "#1E1A16:1.2"`). On cream, leave it off; the shadow does the work.
- **Rotation at rest:** photos and cut-outs 1.5 to 3 degrees, strips and tags 1 to 2 degrees, mixed
  signs. Nothing sits at exactly 0 except the ground and full-frame plates.
- **Scale:** a hero cut-out fills 55 to 75% of the frame height; supporting pieces 25 to 40%; props
  and stamps 10 to 15%.
- **Holes:** a matte from Apple Vision keeps whatever is enclosed (the grass inside a wheel). With a
  paper margin this reads as a scissor cut. Keep it unless the hole is the point.
- **Engravings and line art on white** (old adverts, patent drawings): do not cut them. Place them
  with `mix-blend-mode: multiply` so the white drops out and the ink prints on the paper, or make them
  a clipped print with `paper.py cut in.jpg out.png --edge cut --border 2% --tone sepia`.
- Halftone dots and two-colour prints are one more treatment for a soft photo:
  `../video-core/scripts/halftone.py` (a cut-out person as dots), `../video-core/scripts/dither.py`
  (a whole image in two colours). One treatment per film beyond the base tone.

## Shadows

One light for the whole film, from the top left, so every shadow falls down and to the right.
Shadow colour is a warm dark, `rgba(43,33,24,a)`, never neutral black or grey.

| State | Contact shadow | Cast shadow | Scale |
| --- | --- | --- | --- |
| Resting piece | 0 1 px, blur 1.5 px, 35% | 6 px 12 px, blur 14 px, 28% | 1.00 |
| Lifted (landing or picked up) | none | 14 px 26 px, blur 28 px, 22% | 1.03 to 1.06 |
| Tape or a strip on a photo | 0 1 px, blur 1 px, 30% | 3 px 6 px, blur 8 px, 25% | 1.00 |
| Big band or sky strip on a dark ground | none | 0 30 px, blur 60 px, 50% | 1.00 |

- In CSS the pair is `filter: drop-shadow(0 1px 1.5px rgba(43,33,24,.35)) drop-shadow(6px 12px 14px rgba(43,33,24,.28))`.
  `drop-shadow` follows the PNG's alpha, so a cut-out casts its own silhouette.
- Many large filtered layers slow a browser render. For pieces that never lift, bake the shadow:
  `paper.py cut ... --shadow` (the same two layers, at the piece's scale).
- A piece's shadow grows while it is in the air and shrinks as it lands (motion.md, the Piece
  snippet). That change is most of what makes a landing read as paper.

## Type

All from Google Fonts (OFL or Apache-2.0), at most three families a film. Load fonts before the
first frame renders (`../video-core/references/engines.md`).

| Job | Face | Size at 1080 | Notes |
| --- | --- | --- | --- |
| A key word, a year, a place | Playfair Display 900 (italic for a wordmark) or DM Serif Display | 110 to 180 px | tracking -0.02 em; a year can be 300 px+ |
| A headline line | the same serif | 64 to 90 px | at most 6 words, at most 2 lines |
| Labels and tags | Oswald 600 or Archivo Black, caps | 28 to 36 px | tracking 0.08 to 0.12 em |
| Dates, sources, small print | Special Elite or IBM Plex Mono | 20 to 24 px | the "typed" voice of the film |
| Captions of the voice | a plain sans, 600 weight | 30 to 36 px | one rail at the bottom, hard cuts between cues |

- Words on screen hold at least 0.4 s per word plus 0.5 s.
- Never set a real newspaper's masthead or a brand's logo as decoration. Invent the paper's name.
  A real front page from the period is a source, not decoration (sourcing.md, Rights).

## Labels, highlights and marks

- **Tag:** a paper strip (`paper.py strip --size 520x90 --sides lr`) with the label in caps, held by
  a piece of tape: semi-transparent `#F3E9C8` at 70%, about 18x60 px, torn ends, across one corner.
- **Red chip:** white caps on the accent, for a place or a role (`MAHARASHTRA, INDIA` style).
- **Highlight:** a yellow bar behind the words, sweeping left to right in 0.4 s. Never pre-printed:
  a highlight that just appears reads as printed on, not marked.
- **Hand circle:** a red marker stroke 6 to 8 px wide, 1.2 to 1.4 turns so the ends overlap, drawn on
  in 0.4 to 0.5 s. It must sit on the feature it marks: crop the rendered frame and check.
- **Arrow:** a drawn curve with a short label (three words at most) whose tip touches the subject.
  An arrow without a label has no job; cut it.
- **Stamp:** a date or a word in red caps inside a rough box, rotated -6 to -10 degrees, multiply,
  with patchy ink (the fibre texture as a mask at 30%).

## Map cards

- **Base:** a public-domain map scan (Library of Congress, Wikimedia Commons), toned to the look, or
  Natural Earth shapes (public domain) drawn with d3-geo as cut paper: land in the paper colour,
  water as blue paper `#9DB9C4` with grain, borders inked 1.5 px.
- The map is a card in the collage (torn or cut edges, a shadow, rotated 1 to 2 degrees), never a
  full-screen GIS view. The camera pushes into it (motion.md, Maps and charts).
- **Route:** the accent, 6 px, dashes 18 px with 10 px gaps. **Pins:** paper circles about 22 px with
  an ink dot. **Place names:** on tags, not floating text.

## Chart cards

- A printed card (`paper.py strip --size 900x640 --sides "" --edge cut`), title in the serif, a source
  line in the typed face at the foot ("Source: city census, 1900").
- **Bars** are cut paper: the accent for the bar that matters, ink or grey paper for the rest, each
  rotated by up to 0.5 degrees. Five bars at most. **Lines** are inked by hand and draw on.
- One chart, one idea. A before and after uses the same scale on both sides, or the comparison lies.

## Composition

Build each frame in five layers, back to front:

1. The ground (paper, grid).
2. Context plates: a newspaper page, a map, a street, toned down (ink at 60 to 70%).
3. The subject: the cut-out the line is about.
4. The words that explain it, behind or around the subject (a year behind a head, a label on a tag).
5. Depth pieces at the frame's edges: blurred 6 to 12 px and darkened 15 to 25%, cropped by the
   frame, so the frame feels like a close look at a bigger table.

Rules for every frame:

- At least two elements in relation. A lone card drifting on empty ground is a failed frame.
- Pieces overlap: each new piece covers 5 to 15% of one already there. A grid of separate photos is
  a slideshow, not a collage.
- Labels sit within one margin of what they name and never cross a card's edge.
- The composed content covers most of the frame. A mostly empty frame is a choice made once a film,
  for a pause.

## Two frames from one layout

Build every scene so its core fits a centred 1080x1080 square. The 16:9 cut adds context at the
sides, the 9:16 cut adds it above and below, and both come from one timeline.

- **9:16 safe zones:** keep words and faces out of the bottom 220 px and the right 120 px (the
  platform's buttons and caption) and the top 150 px (the account line).
- **16:9:** keep 5% margins for titles; the caption rail sits at about y = 980.
