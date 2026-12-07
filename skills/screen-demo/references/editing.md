# Editing a screen demo

The run is real; the edit makes it watchable without changing what happened. Cut waiting, never
results. Every speed change is labelled.

## Contents

- Retime the take
- Speed honesty
- A long run as a timelapse
- One edit file
- The frame: window card, captions, camera
- Results card and end card
- Before and after, from one link
- A heading card that becomes the scene heading
- Sound
- Finish

## Retime the take

`scripts/retime.sh` turns the raw take into the terminal clip the film plays, in one ffmpeg call:

1. the prompt typed at 1x,
2. the pasted part (a link, a path) already in: its typing frames are cut, so it lands in one go
   like a real paste,
3. Enter,
4. the run, sped up to fit the seconds you give it,
5. the answer at 1x.

```
scripts/retime.sh tapes/take1.mp4 public/term.mp4 TYPE0 PASTE0 PASTE1 HOLD1 ENTER0 RUN0 ANS RUN_OUT TAIL
```

Find the seven raw times as in `references/recording.md` (Measuring a take). `RUN_OUT` is how long the run
plays in the film (3 s held up for a 15 s run, 5.1x); `TAIL` is how much of the answer plays at
1x (about 3 s). The script prints where each piece lands in the cut (`PASTE`, `ENTER`,
`RUN_START`, `RUN_END`, `TERM_LEN`): put those in the film's clock file so the "sped up" tag, the
key-chip for the paste and the sound cues all read the same numbers.

When the paste lands, show a small key chip (`⌘V` or `Ctrl+V`) at `PASTE` so the jump reads as a
paste, not a glitch.

## Speed honesty

- A "sped up" tag is on screen the whole time the picture plays faster than 1x, and only then.
- The answer and every result play at 1x. Speed up the waiting, never the outcome.
- Never show a run clock that contradicts a claim in the post or on the end card. The tag is enough
  and still honest; the end card states the real total time.
- Never join two takes into one run. If the best answer came from take 4, the whole run is take 4.

## A long run as a timelapse

A 30-minute run fits in about 7 s: take one frame every N seconds, blur what is private in those
stills (`references/privacy.md`), and play them back at 30 fps. For a 32-minute run, one frame every 9.1 s
gives 210 frames = 7 s.

```
mkdir -p frames
ffmpeg -i take1.mov -vf "fps=1/9.1" frames/%04d.png
# blur the stills here (privacy.md), then:
ffmpeg -framerate 30 -i frames/%04d.png -c:v libx264 -crf 12 -pix_fmt yuv420p public/timelapse.mp4
```

## One edit file

Keep every edit decision in one small data file the composition reads: the raw times of each kept
piece and the camera keys, `{ t, scale, x, y }` (which point of the recording sits in the middle
of the frame at time `t`). A re-cut is a change of numbers, not of code. The same file feeds the
sound (`../video-core/scripts/mix.py` reads named times), so picture and sound never drift.

## The frame: window card, captions, camera

- **The window as a card** on a plain background, for example a dark terminal card on a cream
  ground.
- **Captions in the maker's own voice,** above or below the card, never over the text that matters.
  Lowercase is fine if that is how they write. One line at a time.
- **A camera zoom per beat** onto the line that matters: the prompt while it is typed, the
  progress during the run, the answer's key sentence. Eased moves; hold still while the viewer
  reads.
- **The first frame is the thumbnail.** It must be whole: the card, the first caption, nothing
  mid-animation.

## Results card and end card

- **Results card:** the top rows of what the run produced (for example the top 8 of 30), drawn
  clean from the run's own output file. Where a value is private, draw stand-ins (`references/privacy.md`).
- **End card:** the honest totals in big type: how many, how long, what it cost (for example
  "20 files / 4 min 12 s / $0.31"). Every number comes from the run's files or the provider's
  billing page.
- **The tool's name** goes on a plain end card ("an open-source CLI, free") or in the post's reply,
  never as an ad inside the film.

## Before and after, from one link

For "how I do X now" posts, tell the whole story from one input, such as a link. The old way first
(the real site, copy the link, a new tab, the bad tool, its chaos), then the same link copied again
and handed to the agent, then the result where the user actually uses it.

Lengths from a finished 27 s film of this shape (an agent that downloads a clip into an edit):

| Beat | Length | What is on screen |
| --- | --- | --- |
| Heading card | 1.2 s | "how i used to do it", alone, silent. Frame 0 is the thumbnail |
| The old way | 7.7 s | the real page, the link copied, a new tab, a made-up tool site (no real brand), pop-ups and redirects |
| Heading card | 0.9 s | "how i do it now", a hard cut out of the chaos; the music starts here |
| Copy again | 2.4 s | the same page, the same link copied |
| The new way | 7.9 s | the agent run: prompt at 1x, paste lands at once, run sped up with the tag, answer at 1x |
| The payoff | 4.6 s | the agent's actual file in the place it is used (an editor timeline), 3.7 s of its best shot playing |
| End card | 2.2 s | the open-source tool's name, "free and open source" |

What held up:

- **Each new place the viewer has to read** (which site, what got copied) needs about 3 s. At
  1.3 s it reads as a blur.
- **A background tab keeps playing in real life.** Its sound carrying on quietly under the new tab
  fills a dead second honestly.
- **The payoff only has to prove it worked: 3 to 4 s** of the best shot. At 8 s it reads as too
  much. End the trimmed clip just before a shot change, never on a flash of the next shot. Find
  the changes with ffmpeg's scene score:

  ```
  ffmpeg -hide_banner -i clip.mp4 -vf "select='gt(scene,0.15)',showinfo" -f null - 2>&1 \
    | grep -o 'pts_time:[0-9.]*'
  ```

- **The old-way tool is invented.** A made-up site name in a made-up look; never a real product
  shown as the bad example.
- **Use the user's real input** (their real page, through a headless screenshot, see
  `references/recording.md`), so the before and after visibly share one link.

## A heading card that becomes the scene heading

A chapter title sits alone, big and centred, then shrinks into the top-left corner while the
scene's window rises in under it. It reads as one continuous thought, and every scene's heading
rests on the same pixels.

- Draw the heading once at the big size and only scale and move it: `translateX` from -50% to 0
  with `scale` from 1 to (small size / big size), transform origin top-left.
- The move takes 16 frames. Start the window about 7 frames after the words move, or the two cross
  mid-screen.
- The first card is whole on frame 0: it is the thumbnail.

## Sound

- **A calm bed** (a lo-fi loop works) with its bar lined up with the moment the run starts.
  Measure the bar with `../video-core/scripts/beatgrid.py`. CC0 tracks need no credit; check the
  licence anyway (`../video-core/SKILL.md`).
- **Small real sounds:** soft key clicks under the typed prompt, one click for the paste, one for
  Enter. `../video-core/scripts/sfxgen.py` makes `key_soft.wav` and `tick.wav`; the Kenney CC0
  set in `../video-core/assets/sounds/kenney/` has mouse clicks.
- **No whooshes or risers on a terminal.** The film is calm; the result is the moment.
- Mix with `../video-core/scripts/mix.py` from the same clock file, check with `mixcheck.py`.

## Finish

- Only ever show cuts. A muxed preview of raw, uncut footage reads as unfinished work, even to a
  friendly viewer.
- Render muted, put the mix on with `../video-core/scripts/master.py` (-14 LUFS, peaks under
  -1.5 dBTP), and make the posting files with `../video-core/scripts/deliver.py`. Remotion writes
  full-range video; `deliver.py` converts it to TV range with `+faststart` for X.
- Run the core checks (`../video-core/SKILL.md`) and this skill's Checks before the user sees it.
