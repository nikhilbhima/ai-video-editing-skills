# Look: UI story

The app's own interface tells one tiny story, fast: a question types itself big, the camera dives
through it, one piece of the UI splits into the choices, the app builds itself, the world changes
colour as a word is retyped, and it ends on the cursor and the icon. Made for a redesign, a new theme
or a release whose change is visual. Works muted.

## When it fits

- A new look, theme or redesign; a release you can see rather than explain.
- The UI has a few parts that can move on their own: a card, a toggle, an indicator, a menu bar or
  lock screen item.
- It plays on X or as a short site hero, 15 to 20 s.
- Poor fit: a feature that needs words to explain (`looks/feature-reel.md`), the product's real
  uses (`looks/product-launch.md`), a value carried by a voice (`looks/quote-film.md`).

## The shape (about 19.5 s)

Upbeat glassy pop at 120 BPM: a beat is 0.5 s, a bar 2.0 s. The seconds are from the film that
built this look; the kick at 4.0 s, the drop at 14.0 s, the last hit at 17.0 s.

| Beat | Seconds | What happens |
| --- | --- | --- |
| Hook | 0 to 1.5 | A question types itself big with a live cursor ("new look?"). Glass chips of the UI's parts pop round it on the half beats, at three depths. |
| Push and whip | 1.5 to 2.7 | The camera dives at the word, the chips fly past, the version number under it, then a whip up with motion blur hides the cut. |
| One piece | 2.7 to 4 | One UI part lands alone and shows it is alive (a meter fed a real take's levels). |
| Split | 4 to 6 | On the kick, the piece divides like a cell into the choices, each a labelled card with its own live part. |
| The app | 6 to 8 | One card grows into the app's window; its rows build top to bottom; the other choices pop round it as bubbles, one per beat. |
| In place | 8 to 12 | A whip to where the UI lives in real use (the menu bar, the lock screen). Two bars: one real use close up, then on each beat the context glides to the next app, the old one sinking back and blurring. Pull back to the whole device by about 11.3. |
| Retype | 12 to 14 | A word types big ("dark"). In the music's one silent beat it is deleted; on the drop its opposite types ("light") while the new colour floods out from the cursor. |
| The new world | 14 to 16.5 | The app rises in the new colour, bubbles on the beats. |
| Sign-off | 16.5 to 19.5 | Everything leaves but the cursor. On the last hit the icon pops, a ring of dots draws round it, the choices land on the ring, the URL types itself. Hold 2.5 s. |

## The craft

- **UI only.** No voice, no dictated line, no long cards. The only words are the question, the
  retyped word, the version and the URL. Every part on screen is the product's real UI, drawn from
  its CSS and states (`references/real-ui.md`).
- **The cursor is the thread.** Every word types itself with a live, blinking cursor, and the film
  ends on the cursor alone before the icon.
- **Depth makes it modern.** Chips at three depths (smaller and softer further back) and a camera
  that pushes and whips. Every scene change hides inside a whip with motion blur.
- **Bubbles land on the beat** with a spring: overshoot, then settle. The drop is the colour
  change, not a logo.
- **Motion true to the product.** Read how each part really moves in the app's code. A first try
  that invents motion (a panel that folds and reopens on every beat, with a camera punch) reads as
  awkward; a smooth glide from one state to the next reads as the product.
- **Focus holds the eye.** While the camera is close on a small part, the app behind stays soft;
  it comes sharp as the camera pulls back, so the eye never splits between the two.
- **Things make room.** When a piece lands on a ring or a row, the dots or items under it part to
  make way; nothing runs straight through another shape.
- **Never an empty frame.** A whole-screen zoom on a small part (a notch, a menu bar item) leaves
  the rest of the frame empty. Keep the app under it, start close on the part, then pull back.
- **Glass in one shader.** Glass shapes drawn in one WebGL shader are one union: two that overlap
  melt into one and average their fill. Anything that sits on another glass shape (bubbles on the
  window) is DOM glass with a backdrop blur instead. Make a window's glass a bezel about 12 px wider
  than the page, so the bent edge frames the UI and never bends its content.
- **Give a section more time on the bar.** Repeat the bar of the music that sounds most like itself
  (two bars matching at about 0.9 or better), and to end sooner, jump on a bar line to the track's
  last hit. Splice in the beat's own breath with a short crossfade
  (`../video-core/scripts/recut.py`), then move every later time in the clock by the same amount.
- **Live meters from real takes.** A meter or indicator in the UI moves with a real recording's
  levels (`../video-core/scripts/voicedata.py` or `../video-core/scripts/bands.py`), muted in the
  film.
- **Sound placed, not looped.** About 100 short effects (glass taps, pops, clicks, slides, the app's
  own start and stop sounds) placed on the clock and mixed to -14 LUFS
  (`../video-core/scripts/mix.py`).
- **Check the range from raw frames.** A levels filter flags a few ringing pixels at hard edges as
  out of range. Read blacks and whites from percentiles of raw frames instead (16 and 235 in TV
  range).

## Keep and change

- **Keep:** the question in the first 1.5 s, the split on the kick, the retype across the silent
  beat and the drop, the cursor ending, UI only, under 20 s.
- **Change:** the words, the parts, where the UI lives, the colours, the music, the number of
  choices (two to four).

## A case: a calendar app's new themes

Hook: "new theme?" types itself among chips of the app: the icon, an event card, the week strip, a
widget, a tick. The camera dives through it past "4.0" and whips up. One event card lands and its
progress ring fills. On the kick it splits into three theme cards: Paper, Night, Neon. Night grows
into the week view, its days building left to right, the other two themes popping round it. A whip
to the lock screen: the widget shows the next meeting, then on each beat it glides to a different
day. "night" types big, is deleted in the silent beat, and "day" types on the drop as the light
floods out. The light week view rises. The cursor alone; the icon pops on the last hit with the
three themes on its ring, and the URL types itself.

## Learned from

The motion of Miles Holden's ([@themilesholden](https://www.instagram.com/themilesholden/))
"Sketch to Game Night" reel: a word that types itself among floating glass chips, the push and whip
through it, a card that splits, a retyped word, the lone cursor ending. Made horizontal and rebuilt
for a product's new look; its sketch panel, photo sky and gradient left out.
