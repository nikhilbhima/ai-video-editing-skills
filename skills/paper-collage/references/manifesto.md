# The manifesto variant: one spoken belief over a storm of treated images

The fast cousin of the paper collage. A 45 s film that sells a belief, not a feature: one voice says
a short thesis, and under it a new found image arrives every few frames, each in a different
graphic treatment. The picture stops only on the key lines. Small captions type on with the voice.
No title and no logo until the end, or none. Studied from @legitimatetiger's manifesto film on X
(46 s, 4:3), measured cut by cut.

## When it fits

- A brand or a person that stands for an idea bigger than a product (privacy, permanence, taste,
  speed of thought), and a voice that can say it in one sentence.
- A teaser before a launch, a manifesto post, a "why we exist" film for an about page.
- Not for showing how something works. It has no room for a screen or a chart; that is the main
  explainer shape (SKILL.md).

## The shape

| Time | Beat | Pace |
| --- | --- | --- |
| 0 to 3 s | The thesis: frame 1 is a thin colour-split light streak on black with the first word typing on. The whole sentence lands by about 3 s, and is said twice in the first 7 s. Repetition is the hook | 30 to 36 image changes per 5 s |
| 3 to 25 s | The argument: one image per word or two | 28 to 33 changes per 5 s |
| 25 to 38 s | The hold: the pace drops to 8 or 9 changes per 5 s. The two longest shots are here (about 4 s and 6 s), the quietest picture under the biggest line | 8 to 9 per 5 s |
| 38 to 45 s | The surge on the closing line, a burst of coloured ink, then black | about 40 per 5 s |

The music bed never drops out under the voice. The reference sits near -9 LUFS integrated; deliver
at the core's loudness target instead (`../video-core/references/finish.md`).

## The craft

- **Captions:** small (about 4% of the frame's height), white italic grotesk with a thin dark outline
  and a soft shadow, centred a little above the middle, two lines at most. Letters type on in time
  with the voice: spread each word's characters evenly across its duration from
  `../video-core/scripts/words.py`. The sentence builds, then clears when it ends. Treatments go on
  the image layer only, never on the captions.
- **One treatment per image, a different one each time:**
  two-colour halftone (`../video-core/scripts/dither.py`), an ASCII render (the HyperFrames
  `ascii-render-pass` block), hard black and white threshold, invert, thermal false colour
  (`ffmpeg -vf "format=gray,format=yuv420p,pseudocolor=p=turbo"`), an RGB split
  (`rgbashift=rh=-6:bh=6`), thin white boxes around faces or people (from
  `../video-core/scripts/faces.swift`), a white silhouette cut out over fire
  (`../video-core/scripts/objcut.swift`). The palette swings between acid green, violet-blue,
  greyscale and white grounds.
- **Literal images, fast:** each image is roughly what the word under it says ("circumstances" over a
  scanned city). The speed keeps it from reading as stock.
- **A motif that returns:** pick one image for the idea (an eye, a lock, a key, a wheel) and bring it
  back three times, once as a portal: a circle grows out of its round part into the next shot
  (`../video-core/references/moves.md`, Portal through a feature), then the same image returns in two
  more treatments.
- **Cosmic and anatomical pictures** (galaxies, an eclipse, a brain scan, a fingerprint) carry "mind"
  without saying it. Choose the family of pictures that carries the user's idea.

## Making it theirs

- The voice is the film. Use the user's own recording or a voice they may publish. A famous speech is
  the user's call on rights, named in the plan (`../video-core/references/licenses.md`).
- Images: public-domain and CC0 sources first (sourcing.md), the user's own photography, generated
  stills only for abstract textures. Found footage from films and other creators is what such films
  often use; a brand cannot.
- Keep the thesis to one sentence the viewer could repeat. Say it twice.
- The brand's colour can be the one constant through every treatment, or arrive only at the end as
  the single coloured frame.
- End on the line, then the mark for a beat, then black. No URL card.

## Build notes

- 8 to 12 images a second means 300 or more pictures for 45 s. Pull them with museum.py in batches
  by word (one query per key word of the script), and treat them in one script pass.
- Cut on the frame grid: at 24 fps an image holds 2 or 3 frames in the fast runs. Write the cut list
  from the word times first, then fill it with pictures.
- The motion check (`../video-core/scripts/motionqa.py`) should show near-constant change except in
  the hold, which must read as planned (`--holds`).
