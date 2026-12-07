# Look: B2B product animation

A calm 60 s film for a business tool: name the buyer's daily pains one by one, bring the product
in as the thing that connects them, show it working in real UI, then three outcomes and one
button. No voice. Every line is two to five words.

Measured numbers: `looks/b2b-product-animation.beatmap.json` (sections, cuts, tempo, loudness, drops).

## When it fits

- A B2B or workflow product whose buyer already feels the pain every day (ops, finance, support,
  sales, hiring, scheduling).
- There is real UI to show, but the story is the before and after, not every feature.
- It plays where people watch muted and judge: a site hero, LinkedIn, a sales deck, a launch post.
- Poor fit: a consumer app that sells a feeling, a one-gesture product (`looks/product-launch.md`), or an
  X crowd that wants a hook in one second (this hook is a slow five).

## The shape (about 60 s)

100 BPM, bar 2.4 s, about -25 LUFS (a quiet bed under the picture). The section lengths are the
part to copy; scale the times in proportion for a shorter cut.

| Section | Seconds | Share | What happens |
| --- | --- | --- | --- |
| Hook | 0 to 5 | 8 % | The buyer's world as small floating icons of their tools, then one plain line naming the mess. |
| Problem | 5 to 22.5 | 29 % | Seven pains, one every 2.5 s, each a two to four word line with its own small visual. The last three are the cost (customers wait, costs rise, revenue is missed). The music drops in at 5.4 s (+19 dB). |
| Solution | 22.5 to 34.5 | 20 % | The logo lands on the second drop (22.7 s). One category line, then three "Connecting X" lines that answer the pain list. |
| Demo | 34.5 to 48 | 22 % | Real UI, one workflow, small and calm: a table, a panel slides in, an approval. One line in the middle says what people still decide. |
| Benefits | 48 to 54 | 10 % | Three outcomes stacked one at a time, each the reverse of a pain. |
| CTA | 54 to 60 | 10 % | The wordmark big, one small button ("Book a demo") clicked by a cursor. |

## The craft

- **Every problem line has its twin later.** The pains set up the "Connecting ..." lines and the
  three benefits; nothing is said only once.
- **Two surfaces, swapped.** A warm light canvas and one deep brand colour, alternating between
  sections, so the change between sections is a colour change, not a jump.
- **Morphs over cuts.** Nine hard cuts in 60 s; most changes are elements moving, stacking or
  pushing inside one canvas. Shots hold 6.3 s on median (2.2 to 9.7 s), so every line gets read.
- **One visual idea per pain,** kept simple: stacked cards for waiting, an arrow for cost, a
  search bar burying cards for "searching for context".
- **Isometric white 3D** (tiles, small buildings) for the product's world; real UI only in the
  demo (`references/real-ui.md`).
- **One serif for the brand name, a small sans for the rest.** No big headlines anywhere except
  the wordmark.
- **A quiet mix.** A bed at about -25 LUFS with two clear drops (the problem start, the logo).
  Master louder for X with video-core's `master.py`; the shape stays.
- **Sound on the UI.** A soft click on every UI action and a whoosh on every section change.
- **The CTA click** is a real pointer on an arc (`parts/remotion/arc-pointer.tsx`), not a
  straight diagonal.

## Keep and change

- **Keep:** the six sections and their shares, the pain-to-benefit twins, two lines or fewer on
  screen at a time, the calm tempo, no voice.
- **Change:** the pains (in the buyer's own words), the surfaces (the product's own colours, not
  the reference's cream and green), the 3D world, the button's words.
- Write the buyer's real pains first, from sales calls, support tickets and reviews; the film is
  only as good as that list. Keep seven or fewer.
- Match every pain to a capability and to one benefit before drawing a frame.
- For X, cut the hook to 2 s and lead with the sharpest pain; keep the rest of the order.

## A case: a scheduling tool for clinics

Hook (0 to 5 s): calendar, phone and sticky-note icons drift on cream; "Clinics run on" then
"twelve different calendars". Problem (5 to 22.5 s): "Double bookings", "Phones ring all day",
"Notes on paper", "No-shows go unseen", then the cost: "Patients wait", "Staff burn out", "Slots
sit empty". Solution: the mark lands on the drop, "One schedule for the whole clinic", then
"Connecting rooms / staff / patients". Demo: the real week view, a booking panel slides in, a
reminder is approved. Benefits: "Shorter waits", "Calmer days", "Fuller weeks". CTA: the
wordmark, "Book a demo", a click.

## Learned from

Titouan Gillet's Vessla.ai film, posted on X as "how great b2b product animation are structured"
(https://x.com/titouangillet_/status/2121274000810868804). Gillet (@titouangillet_, vizionary.fr)
makes launch films for tech companies and burned a labelled bar under that film (Hook, Problem,
Solution, Demo, Benefits, CTA) that fills as it plays: the lesson is the structure. Only measured
numbers ship here; watch the film at the link.
