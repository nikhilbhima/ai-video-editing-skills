# Look: feature reel

One feature, its real uses: the feature's key or button, then different real uses, one per stop,
each with its own app, its own request and the product's real answer. A shortcut explainer is the
same look for a set of keys. Often made as a series of two to four short films.

## When it fits

- One feature deserves its own film (a new button, a shortcut, an integration).
- The feature does different things in different places, and each can be shown in a real app.
- It plays as a follow-up after a launch, in a changelog post, or in a series on X.
- Poor fit: the whole product in one film (`looks/product-launch.md`), a feature that looks the same
  every time (one demo dressed up five ways bores by the third).

## The shape (15 to 30 s each)

Upbeat modern electronic around 120 BPM (a bar is 2.0 s).

| Beat | Seconds (24 s reel) | What happens |
| --- | --- | --- |
| The key | 0 to 2 | The feature's key or button, framed big (a key about 230 px wide at 1080p), its action named under it: hold, tap twice, press. |
| Stops | 2 to 20 | One use per stop, 3 to 10 s each (four stops of about 4.5 s in a 24 s reel; up to seven in a 30 s reel). Each stop: the request, the app it lands in, the real result. |
| All of them | 20 to 22 | For a shortcut explainer: a final card of every key and what it does. |
| End card | 22 to 24 | The icon and the name; hold at least 2 s if the reel stands alone. |

A teaser cut of a feature is 8 to 15 s: the key, one use, the result, the name.

## The craft

- **Real answers beat written ones.** Run each request through the product itself (or its API)
  and show the real output. Reword the request until the real answer fits the frame; never edit
  the answer.
- **A streamed answer grows line by line,** as a real chat does (`parts/snapcn/answer-stream.tsx`
  has the mechanism). Read the app's code for behaviour the designs don't show, such as a Send
  button that turns into Stop while the answer streams.
- **Keys set inside sentences.** A shortcut is shown as a keycap inside the line that names it
  ("Press [Cmd] [K] to find anything"), the cap the same height as the type.
- **Other apps by their real icons.** Each stop's app is recognisable in a fraction of a second.
- **A physical hero object** (a keyboard, a device): a few 4K stills of it (photos, or Blender
  renders where the machine allows), animated in 2D under a camera; overlays placed on each key
  from a map of key positions. Switch between key states with a hard cut, never a cross-fade.
- **Every stop different:** a different app, request and result. Repeating the same sample line
  reads as a demo.
- **End card with a playful pop:** the mark's last piece overshoots to about 1.25 and settles to
  1 (the starter's `Lockup`).

## Keep and change

- **Keep:** the key first and big, one use per stop, real answers, 3 to 10 s a stop, the series
  feel (same opening and end card across the reels).
- **Change:** the uses and their order, the apps, the music, how the key is drawn.

## A case: a budgeting app's Split button

The key (0 to 2 s): the Split button, huge, "press" under it. Stops, about 4.5 s each: a dinner
receipt photographed and split four ways with each share; a month's rent split three ways with the
due date; a road trip's fuel split by distance; a birthday gift split with a reminder sent. Each
shows the app's real result screen. End card: the icon, "Split anything.", the URL.

A second reel in the series could do the same for its weekly summary, with the same opening and
end card.

## Learned from

Original method.
