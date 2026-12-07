# Look: hype trailer

A launch that should feel big: a point of light, a claim in two short lines, a hit that breaks
the frame, a real silence, the drop with the name, then one upgrade per two bars told as a number,
a surge, the lockup.

## When it fits

- A big launch, a new version, or a partner's launch that you are celebrating with them.
- The upgrade can be told as numbers people feel ("90 km of range, up from 55").
- It plays on X with sound on, or on a launch page above the fold.
- Poor fit: a product that needs its UI explained (`looks/product-launch.md`), a calm business tool
  (`looks/b2b-product-animation.md`), anything with no real numbers to show.

## The shape (30 to 40 s)

A dark, epic score (industrial or cinematic hybrid). Drop at about 14 s.

| Beat | Seconds (36 s film) | What happens |
| --- | --- | --- |
| Light | 0 to 3 | A point of light or a single line on a near-black stage. Never an empty frame, not even frame 0 (X shows it as the cover). |
| Claim | 3 to 9 | A quote or claim in two short lines. Words land faster than a voice would say them, then each line holds at least 1.5 s. |
| Break | 9 to 12 | A hit that breaks the frame: a blade slice (the two halves slide along the cut and burn out, no black gap after), or cinema bars that slam shut. |
| Silence | 12 to 14 | A real silence of 0.5 to 1 s. |
| Drop | 14 | The name slams in from about 3.2x scale to 1 in 0.32 s with true motion blur, a big shake and a warm flash. |
| Upgrades | 14 to 30 | One upgrade per two bars, each a number with its story ("Charges in 2 hours", "18 kg, 4 kg lighter"). |
| Surge | 30 to 32 | The numbers surge together: streaks race along the line, a short colour split on the hit. |
| Lockup | 32 to 36 | The cinema bars blast open, the lockup lands, a small playful sound after the bang, a hold of 2 s or more on the tail. |

## The craft

- **One list of hits drives the frame.** Each hit has a time, a strength and a decay; the same
  list drives a seeded shake, a scale kick and a warm flash, so the picture feels the music. The
  starter's `starter/src/lib/fx.ts` (shake, flash) and the `HITS` list in
  `starter/src/Film.tsx` are this pattern.
- **True motion blur only while the move is fast.** Remotion's `CameraMotionBlur` at shutter angle
  240 with 7 samples, switched on for the fast window only. Its children read the frame themselves
  (`useCurrentFrame()`); a time passed down from the parent freezes every sample on one frame. A
  fast-expanding ring inside it renders as six rings: end the blur window before it.
- **Text with no voice** lands faster than speech: take the word times of a spoken take and play
  them at about 0.55 of that pace (the `pace` argument of `timedWords` in
  `starter/src/lib/voice.ts`), or land words on an even gap of about 0.16 s. With a voice, each
  word lands on its spoken time.
- **Numbers, not specs.** Tell each upgrade with a number and what it means, never with spec labels
  (model ids in boxes, version tables). Whole numbers that land with a small kick; counters that
  roll like an odometer smear grey under motion blur. Specs go in the post text.
- **No history a stranger won't follow** (a month-by-month timeline is the first thing to cut).
- **A partner's launch:** credit them honestly ("Powered by X" on the end card). Promote them;
  don't take their credit.
- **Sound:** the silence before the drop does more than a riser. Big hits on key words: the word
  lands on the drum hit and the frame surges.

## Keep and change

- **Keep:** light before words, the break, the silence, the drop at about 14 s, one upgrade per two
  bars, the surge, the playful beat after the bang.
- **Change:** what breaks the frame (a slice, doors, a shutter), the colour of the light (the
  brand's one accent), the numbers, the score.

## A case: a bike brand's new e-bike

Light (0 to 3 s): a single headlight switches on in the dark. Claim (3 to 9 s): "Hills were the
reason you drove." then "Not anymore." A blade slice splits the frame along the road line (9 s).
Silence. The drop at 14 s: the model's name slams in with the bike's silhouette. Upgrades, one per
two bars: "90 km of range, up from 55", "Charges in 2 hours", "18 kg, 4 kg lighter", "Locks from
your phone". The surge: the four numbers streak into one line. Lockup: the bars open on the
bike, the wordmark, the URL, and a bicycle bell after the final hit.

Every number in a real film comes from the product's own spec sheet, with its source in the
direction file.

## Learned from

Original method.
