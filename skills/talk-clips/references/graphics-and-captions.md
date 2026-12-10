# Graphics over the speaker, and words on screen

On a clean set the speaker stays in frame for the whole clip and the graphics come to them. Captions
carry the speaker's words, word by word, and nothing else.

## Contents

- Graphics over the speaker
- Pick graphics by what the speaker is doing
- Inserts that explain themselves
- Captions
- Keywords
- Type cards and a word behind the head
- Colour

## Graphics over the speaker

Two layouts fail every time: full-screen graphic cut-aways on black (the graphics take too much of the
screen time), and grey boxes standing in for people or things. A storyboard with the graphics placed
over the speaker on their real set is the one that gets a yes.

- The speaker dims under a graphic (a dark tint of the brand colour at about 60%, a 3 px blur) and comes
  back after it. Never cut to black for a graphic.
- Generated objects (for example a stack of glass layers in the brand's 3D style, made as stills) come
  off their black ground so they float over the speaker:

  ```
  swift ../video-core/scripts/objcut.swift layer-1.png layer-1-cut.png
  ```

  Check each result over a mid-grey: a thin glass rim on black can come out partly missing. Make one
  still per build state. Each layer lands on the word that names it; the object's foot stays put while
  the camera pulls back as it grows; a small numbered title rides on top.
- No soft glow pool under a floating object. Over a white shirt it reads as a grey smudge.
- "The old way" can be shown with the speaker alone. In a founder podcast about a note-taking app, the
  founder lists the five apps a team juggled before it: punch-ins alternate on each app named, the names
  appear as keywords, the picture drains to grey. Colour comes back on the product's name. Then the
  pieces fly in one per word and lock together on the payoff ("all in one notebook").
- A graphic's exit ends before the next camera cut, or it leaves a ghost over the face on the new shot.
- Proof points as small objects over the speaker: a checklist that ticks on each word as it is said
  ("encrypted", "offline", "open source"); an award or standard the speaker names, as a small glass
  badge on that line.
- A UI card leaves fast: two frames of horizontal slices offset with a slight red and blue split, then
  it squashes to a bright line and goes (about 5 frames in all). A long break-up into pieces reads as
  awkward.
- A cutaway on the key line, 1 to 2 s (Naomi Metzger's `/printcutaway`, github.com/naomimetzger/cookbook):
  hard cut to the speaker as a black-and-white halftone cut-out on pale grid paper, stepping at 12
  poses a second while the lips still follow; a blue pen ring draws on over 4 poses; up to 3 big words
  land as said, the last one red; the only camera move a slow 3.5% push; one bounding box across every
  pose so the head is never cropped; hard cut back. Build it from `cutout.md` and `halftone.py`; her
  repo's licence lets you learn from it, not copy it into another tool.

## Pick graphics by what the speaker is doing

Decide this before pitching a look:

- **Explaining something technical:** cards in the brand's own product-UI style that build as each part
  is named. A few per clip, only where there is a process or a list. A technical talk gets cards, not a
  story treatment, even when a story pitch looks richer on paper.
- **Telling a story:** real footage and images (archive film, real documents), each one readable at a
  glance.
- **A big moment worth a heavy push:** 3D objects. Keep a good studio set and put the objects over it.
  Cut the speaker out only when the background is the problem (a sponsor wall, a messy stage; see
  `cutout.md`).

## Inserts that explain themselves

An archive insert over a talk must explain itself to a stranger in one glance.

- An old ledger page shown on "we were always careful with money" confuses: nobody can read why it is
  there. A 1950s shop sign that says the idea in its own words ("Fresh every morning" over a baker's
  line about baking overnight) does not.
- A list of three roles reads best as three labelled strips of real people doing each job, each landing
  on its word.
- When the speaker lists things while holding or pointing at an object, each item can pop in as a small
  label around it, one per spoken word, tracked to the object.

## Captions

- Captions appear word by word as they are said, with no bounce or scale pop on each word. Words not
  yet said are not on screen at all: faint ones are unreadable over a white shirt.
- Hold each line about 0.2 s after its last word ends; let the next line wait up to about 0.15 s for
  it. Switching lines at the next word's start drops the last word the instant it lands (in fast speech
  it is on screen for under 0.3 s), and viewers read it as the words being cut off.
- Hold the final line about 0.5 s before the end card, on real frames, not a freeze.
- No trailing full stops or commas on caption lines. A question mark only when the line is a question.
- A stutter or repeated word the voice keeps ("that, that") shows once on screen.
- Captions carry the speaker's words only. The other person's fillers and replies ("Mm-hmm", "Thank
  you") are heard, not captioned, and captions stop on the speaker's last word.
- A caption line keeps one position for its whole time on screen. One that moved up for two frames as a
  graphic left under it read as a glitch.
- Captions step aside while a full-screen type card is up; the two collide in the middle of the frame.
- Match the brand's own captions by measurement, not memory. Crop a caption from one of their posts and
  render the same words in each candidate weight beside it: a brand's clips can use its typeface in a
  heavier cut with tighter spacing than the weight first picked.
- Size from their posts in the same orientation as yours. A 16:9 clip sized to match their 9:16 Shorts
  by share of width came out twice too big. Measured on one brand's channel: horizontal posts mostly
  had no burned-in captions; the captioned ones ran 30 to 35 px capitals on a 1080 frame, lines up to a
  third of the width, near the bottom. A 9:16 caption is about half the frame's width.
- Another placement: two or three caption words in the empty space either side of the speaker's head,
  at head height, instead of at the bottom (@dopemotionzone on Instagram). Only on a steady, centred
  speaker with room on both sides.

## Keywords

- Keyword colour alone fails over a white shirt and a coloured suit. White text on a solid accent box
  that swipes in with the word reads on any background; a red box for danger words.
- On a dark set over a dark jacket, coloured keyword text can replace the box: a light shade of the
  accent, semibold, a soft accent glow and a dark halo (`text-shadow` at 3, 10 and 40 px).
- A keyword in a light accent over a white shirt disappears: use a deeper shade of the accent and the
  same dark halo, and check it over the shirt at full size.
- Test the candidate styles on three real frames (a dark jacket, a white shirt, the brightest part of
  the set) before choosing.
- A keyword lockup reads premium: the lead-in words small, the one keyword huge (the brand's display
  face in its colour), the rest small under it.
- A serif italic only when the brand's own type has one. Editors now read a default serif italic as a
  sign that an AI tool made the edit.

## Type cards and a word behind the head

- A word set behind the speaker's head (the cut-out over it) adds depth for free. Keep it to one or two
  moments per clip.
- It reads best big, but never loses a letter. Size it to stay about 90 px inside both edges at its
  biggest (a slow push and a pulse add 5 to 10%), and set it so the head touches only the letters' feet.
  A cut where the head ate an "e" and the frame's edge ate an "s" went back.
- A word behind the head needs headroom the source may not have. A 16:9 medium shot cropped to 9:16 puts
  the top of the head about 11% down, so the word crosses the hair instead of floating above it. Place it
  there on purpose (its lower third behind the hair reads as depth) and check a still at full size.
- A highlighter over black-and-white print is a light tint multiplied onto the page (a pale shade of the
  accent), never the dark brand colour: dark ink hides the words it is meant to mark.

## Colour

- One accent colour for the brand's own words.
- A second colour only for danger in the story (the outage, the lost file, the missed deadline): red
  text, a red outline on the broken screen, a faint red glow at the frame's edges until the payoff, when
  the accent comes back.
