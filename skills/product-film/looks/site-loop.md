# Look: site loop

A muted film for the top of a website that runs forever: the last frame flows into the first.
Built on one graphic idea that carries every act, so a viewer who joins at any second still gets
it.

## When it fits

- A site hero, a launch page header, a product page background, a looping post.
- Muted autoplay: nothing depends on sound or on reading in order.
- One graphic idea from the brand can carry the whole film (a line, a shape, a letter, a dot).
- Poor fit: a film that needs a voice or a story with a start and an end (`looks/product-launch.md`,
  `looks/quote-film.md`).

## The shape (about 40 s)

A whole number of bars if it has music (at 120 BPM, 40 s is 20 bars). No drop: the seam is the
moment that matters.

| Beat | Seconds (40 s loop) | What happens |
| --- | --- | --- |
| Open | 0 to 2 | The graphic idea is already on screen at frame 0 (it is also the poster). |
| Acts | 2 to 36 | Four to six acts of 6 to 8 s, each the same idea doing a new job: it draws one of the product's shapes, becomes a UI element, underlines a word, travels a route. |
| Return | 36 to 40 | The idea comes back to exactly the frame 0 state. The cut from the last frame to the first is one more match cut. |

## The craft

- **One idea carries every act.** A line that draws shapes is the simplest: a glowing stroke
  along a polyline, its length driven by progress, with a soft glow under it.
- **Whip pans and tilts between acts,** blurred along one axis by speed
  (`parts/remotion/whip.tsx`).
- **Muted by design.** No claim that needs the sound. Short labels only; a viewer may join halfway
  through any line.
- **A music-led loop** is a whole number of bars. Under the last shot, play the track's own beats
  from just before its drop as a second bed, so the restart lands on the drop the way the track
  does. Judge the seam on a preview encoded once from the WAV repeated three times; repeating an
  already encoded file copies the AAC stream and every seam drifts by the encoder's delay.
- **Load fonts before any frame renders** (the starter's `src/fonts.ts`); a loop shows its first
  frames more than any other film.
- **Check the seam:** video-core's `motionqa.py out/loop.mp4 --loop` checks frames 0 to N-1 and
  flags a seam that jumps or repeats frame 0.
- **Deliver for the web:** video-core's `deliver.py` writes a site loop 1600 px wide at crf about
  26 plus a muted copy for autoplay, and a poster image.

## Keep and change

- **Keep:** one idea through every act, a last frame that leads straight into frame 0, whole bars,
  short labels, muted-first.
- **Change:** the idea (from the brand's own mark or product), the acts, the colours, whether it
  has music at all.

## A case: a bike brand's site hero

One line in the brand's green on a dark ground. Act 1: it draws the city's streets from above. Act 2: it bends
into the frame of the bike, then the wheels spin out of it. Act 3: it becomes the route on the
app's real map screen, a dot riding along it. Act 4: it underlines the wordmark. Return: the line
pulls back to the single stroke of frame 0, and the loop starts again on the beat.

## Learned from

Original method.
