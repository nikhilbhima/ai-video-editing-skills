# Look: product launch

What it is and why you want it: the problem in one image, the gesture that starts the product,
the drop as it works, then three to five real uses, one per beat, and the end card. One
continuous camera with whip pans between uses keeps it from feeling like slides.

This file also holds the short forms (teaser, brand ad) and the keynote look built in HTML.

## When it fits

- The product has one gesture and one transformation: a key, a button, a drag, a scan, and
  something changes.
- There are three to five real uses, each in a different place (another app, another screen,
  another moment of the day).
- It plays on X with sound, on a launch page, on Product Hunt.
- Poor fit: a business tool sold on pains (`looks/b2b-product-animation.md`), one feature in depth
  (`looks/feature-reel.md`), a value with no UI (the brand ad below).

## The shape (40 to 45 s; 30 to 35 s for X)

120 BPM, so a bar is 2.0 s. Drop at about 8 s.

| Beat | Seconds (42 s film) | What happens |
| --- | --- | --- |
| Problem | 0 to 2 | The problem in one image, moving from frame 0, with one short line. Never a logo first. |
| Gesture | 2 to 6 | The gesture that starts it, big: the key, the button, the drag. The camera leans in. |
| Breath | 6 to 8 | The build peaks, then half a second of real silence right before the drop: worth more than any riser. |
| Drop | 8 | The product works: the transformation in one move, on the hit. Name the product here or at the lockup, not both. |
| Uses | 8 to 32 | Three to five uses, one per bar or two (3 to 10 s each), each in a different real app or place, each ending on its real result. Whip pans between them. |
| Second moment | 32 to 38 | The best proof, held back until now: the "wait, it does that?" use. The film rises into its end. |
| End card | 38 to 42 | Icon slides in, wordmark, one line, the URL; a small playful beat after the final hit; hold at least 2 s on the music's tail. |

**The 60 s version** (Titouan Gillet's shape): 0 to 4 s grab attention, 4 to 10 s the promise,
10 to 40 s the real demo cut on the beat, 40 to 55 s the second "wait, it does that?" moment,
55 to 60 s the name and the site. His sound rule: a whoosh on every transition, a click on every
UI action.

## The craft

- **The viewer first, the product second.** Before the beats, write who exactly the film is for,
  what they worry about most and how the product answers it, so the uses read as answers
  (`../video-core/references/craft.md`, The viewer first).
- **One continuous camera.** Every use is a place the camera travels to; whip pans of 12 to 18
  frames with a blur along the move (`parts/remotion/whip.tsx`), slow push-ins on holds, a small
  shake on hits. True motion blur only on fast moves.
- **The product in fragments:** the button, the window, the line of text, the result. Never a full
  screen tour. The hero element fills 50 to 70 % of the frame width.
- **A hard cut between two states of one object** (a button up and down, a list before and after).
  A cross-fade between them reads as a mistake.
- **Each use is different.** A different app, a different request, a different result. The same
  sample text in three places reads as a demo.
- **Music:** upbeat modern electronic around 120 BPM, never "inspiring corporate". Scene changes
  on beats, big moments on the measured hits. A section added mid-film must be whole bars, or every
  later hit drifts off the beat.
- **Sound on every action:** a click per UI action, a whoosh per whip, each peak one frame after
  the picture event.

## Short forms

- **Teaser** (8 to 15 s, before or at launch): one image of the problem from frame 0 (big, not a
  small card), the drop at about a third (4 to 5 s in a 12 s teaser), the one transformation the
  product does, the name and the URL. No feature list. If the app isn't public yet, the end card
  says when or where ("Coming in March", "Join the waitlist at ...").
- **Brand ad** (8 to 15 s, a value with no UI: speed, care, simplicity): one object on a clean
  stage, one thing happens to it that proves the claim, a beat of stillness, one line, the logo.
  Almost no words before the line. The test: you can say the idea in one sentence and the film
  needs no words on screen until the end. If it needs a caption on every beat, it is an
  explainer, not an ad.
- **Keynote look in HTML** (about 45 s, HyperFrames): for a web product whose real HTML and CSS
  can be reused. One paused GSAP timeline on a beat grid (a `b(n)` helper returns the time of beat
  n plus the music's first-beat offset), small helpers for every move (land and speak words with a
  stagger, rise, fade, punch on hits, a whip and a vertical push moving two scenes on one curve, a
  one-axis SVG blur written on every seek), the product's real UI pieces as HTML and CSS scaled up,
  grain as a seeded random stepping at 12 fps, each sound effect on its own audio track. Engine
  details live in video-core.

## Keep and change

- **Keep:** the problem first, the drop by about 8 s, one use per beat, the held-back second
  moment, one camera, the end card hold.
- **Change:** the gesture, the uses and their order, the music, the camera path, the end card's
  playful beat (pick one that fits the brand).

## A case: a note-taking app

Problem (0 to 2 s): a desk buried in sticky notes and forty browser tabs, "Forty tabs. Zero
notes." Gesture (2 to 6 s): the quick-capture shortcut pressed, huge. The drop at 8 s: the mess
flies into one clean note. Uses, one per two bars: a recipe from a cooking video becomes a
checklist, a photographed receipt becomes a table, a meeting's to-dos land in a list, a quote from
a book lands with its page number. Second moment (32 s): search finds a note from a photo of a
whiteboard taken weeks ago. End card: the icon slides in, the wordmark, "Write it once.", the URL,
and the note's corner folds down as the playful beat.

Brand ad for the same app (12 s): one sticky note on a desk, a fan switches on and blows
everything else away; the note stays. A beat of stillness. "Notes that stay." The logo.

## Learned from

- Titouan Gillet (@titouangillet_, vizionary.fr): the 60 s shape and its sound rule.
- @leomeethewoo's breakdown of Apple's product films, built on Mike Markkula's 1977 Apple
  marketing memo (empathy, focus, impute): the viewer first.
- The rest is original method.
