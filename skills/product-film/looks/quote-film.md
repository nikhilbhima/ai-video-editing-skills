# Look: quote film

A value the product stands for, said by a real voice. The voice states the thesis in the first
10 to 12 s while the picture shows the sentence word for word; the drop is the name; the product
proves the claim on its real screens, one beat per claim; the same voice closes with a second
line before the lockup.

## When it fits

- The product stands for a value (taste, memory, care, curiosity) more than a feature list.
- There is a real voice to carry it: the founder, an archival interview, a known line from a
  public talk.
- It plays on X with sound on, or on a launch page.
- Poor fit: no real voice (a synthetic voice note standing in for a person loses viewers), a
  product sold on a single gesture (`looks/product-launch.md`).

## The shape (45 to 50 s)

A quiet bed (classical or a soft piano) under the voice, then a score from the drop.

| Beat | Seconds (48 s film) | What happens |
| --- | --- | --- |
| Thesis | 0 to 12 | The real voice says the thesis. The picture shows the sentence word for word: each key word becomes a picture or a moment, and the words are on screen as they are said (X autoplays muted). |
| Drop | about 12 | The name. Slot reels suit it: each letter rolls through pictures from the product's world and lands in the brand's own easing. |
| Proof | 12 to 38 | The product proves the claim on its real screens, one beat per claim (4 to 6 s each). A camera travels into the phone or window and through the real screens. |
| Orbit (optional) | 2 s inside the proof | "Works with everything": the other apps' real icons on rings around the product, items travelling the lines in on the beat, everything spiralling into the product on a bar line. |
| Second line | 38 to 44 | The same voice closes with a second line, over the product or the world it opened on. |
| Lockup | 44 to 48 | The mark lands piece by piece in the brand's own easing, then the name, one line, the URL. Hold at least 2 s on the music's tail. |

## The craft

- **Find the moment through the captions.** Search the source video's captions or transcript for
  the line, then cut only that section. Word timings from video-core's `words.py` place each word
  on screen.
- **Rights are the user's call.** An archival interview or a famous talk is copyrighted: say so in
  the plan and let the user decide. The founder's own recorded voice has no such question and is
  often the better choice.
- **The picture says the sentence.** Every key word has its own image, in order, on its spoken
  time. Never the same line shown in several languages to "prove" anything.
- **Closing on the real voice** beats a narrator's sign-off.
- **The brand's own easing.** Take the curve from the product's CSS (a `cubic-bezier` with a small
  overshoot, for example) and use it for the slot reels and the mark landing. Generic moves (a
  white flash, pop-out cards, titles beside a phone) read as template work.
- **A camera into a phone.** Keyframes of time, zoom and a focus point on the screen, the phone's
  own moves inside it (a push from the right with the old screen sliding 30 % left, a sheet from the
  bottom over a dim), a status bar and home indicator above the screens, a clock that matches the
  story (`references/real-ui.md`).
- **One beat per claim.** Each screen proves one thing the voice said; keep each screen's text
  different.
- **Integration orbit in hand-made 3D:** rings tilted in perspective, icons depth-sorted, paths
  drawn on, items travelling the spokes on the beat, then a spiral into the hub. Real icons only.

## Keep and change

- **Keep:** the real voice at both ends, the sentence shown word for word, the name as the drop,
  real screens as proof, one beat per claim.
- **Change:** the voice and its two lines, the pictures for each word, which screens prove which
  claim, the bed and the score.

## A case: a city library app

Thesis (0 to 12 s): the head librarian, recorded at the front desk: "Everything you want to learn
is already on a shelf somewhere." Each word lands as she says it: "everything" over a strobe of
book spines, "learn" over a child's finger on a page, "shelf" over a long aisle. The drop at 12 s:
the app's name rolls in letter by letter through book covers. Proof (12 to 38 s), one beat per
claim: search finds a book in two branches, a hold is placed, an e-book opens on the phone, a
renewal takes one tap; a 2 s orbit shows the reading apps it works with. Second line (38 s): "You
just need to know where to look." Lockup: the mark's two halves land in the brand's easing, the
name, the URL.

## Learned from

Original method.
