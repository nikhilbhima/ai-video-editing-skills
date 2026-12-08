# Look: one day

One computer, one day, the whole screen in frame. The product sits in the same spot while the apps
around it change from morning to night, one sentence in each, and the wallpaper's light follows the
hours. The last sentence pays off one planted earlier and lands on the song's lyric. Mellow, not
hype: a real song, no sound effects, dissolves only.

## When it fits

- A tool that works in every app (a menu bar app, a keyboard, a helper that lives in every text
  field) and whose point is that it is always there.
- The brand wants warmth over features: a launch for people, a thank-you, a "why we made it".
- A real song that says the product's promise in its own words, licensed or cleared for the post.
- It plays on X or as a site hero with sound, 30 to 35 s.
- Poor fit: a feature that needs explaining (`looks/feature-reel.md`), a hard launch with numbers
  (`looks/hype-trailer.md`), a change you can see in the UI (`looks/ui-story.md`), a film watched
  muted.

## The shape (about 35 s)

A mellow song at about 115 BPM. The seconds are from the film that built this look: five apps, a
lap, a line. The night scene runs longest because it carries the payoff.

| Beat | Seconds | What happens |
| --- | --- | --- |
| Morning | 0 to 3.7 | Work chat at 9:41 AM in the menu bar clock. The product wakes in its spot, one line types into the composer and is sent. |
| Noon | 3.7 to 8.3 | A notes app. One line on a list, the setup the night will pay off ("Book Lisbon for Maya's birthday"). |
| Afternoon | 8.3 to 12.5 | A planning doc. One checklist item. |
| Late afternoon | 12.5 to 17 | A terminal with a coding agent; one request. The wallpaper turns to sunset. |
| Night | 17 to 24.3 | The system in dark mode, a chat with the person who matters. The product listens through the line; at about 22 s the payoff ("Booked Lisbon. Just you and me.") lands on the lyric. |
| The lap | 24.3 to 28 | The windows leave. The product travels the screen's edges once, through the middle of each edge, leaving a long-exposure light trail and a faint ring. |
| Sign-off | 28 to 35 | The promise types in the middle ("with you, everywhere."), the URL under it. Hold to the song's end. |

## The craft

- **The whole screen, all film.** Menu bar (its clock tells the day), every window whole, the Dock.
  Never crop to a detail shot to make text bigger: a first cut at 1.6x on the screen's lower half
  chopped the windows and read as wrong. Scale the UI inside the screen instead: windows drawn at
  about 1.35x their points so a typed line is about 40 px at 1080p, the product at about 1.8x.
- **The product never moves.** It sits in its real spot in every scene while everything around it
  changes. That stillness is the message.
- **One sentence per app.** Each scene is one line typed or spoken in that app. Plant a line early
  (noon) that the night line pays off.
- **Real-app density.** Bare windows read as a lazy AI edit. Give each app what a real one has:
  avatars, reactions, threads, toolbars, an earlier exchange, a group chat in the sidebar
  (`references/real-ui.md`).
- **Faces match names.** Generated avatars (DiceBear's CC0 Notionists set, through its HTTP API)
  are random by seed: pin the style options that decide each face and look at every one. Give the
  viewer's own account its own face.
- **The light follows the day.** Use the system's own dynamic wallpaper: its frames carry the
  sun's position, so morning, noon, sunset and night are the same place at different hours. Pick
  one with a true night. Flip the windows and Dock to dark mode in the night dissolve.
- **Dissolves, never swooshes.** Time passing is a dissolve; the old window fades first so text
  never stacks. The sunset is a dissolve too. No whips, no slides, no sound effects: the song only.
- **Glass that reads as glass.** A Dock with a backdrop blur alone looks like a flat slab. It needs
  a top-edge highlight, a light rim, a hairline, a sheen, and day and night layers that cross-fade.
- **Check every date on screen.** The weekday must match the date.

## The song

A real song, cut like a DJ edit so its intro, its band entry and its key line fall where the
story needs them.

1. Fit a beat grid (`../video-core/scripts/beatgrid.py`) and find the intro's repeating cycle;
   cut whole cycles to start sooner.
2. For a jump (the band entry straight to the chorus pickup), compare the chords at each candidate
   beat and take the closest match, so the join sounds like the song.
3. Split out the vocal (Demucs: `uvx demucs`; with torch 2.0.1 it needs `setuptools<70` and
   `einops<0.8`). Use it to keep a join out of a sung word, and to drive the product's own meter so
   it moves with the singer.
4. Live recordings drift (116 here, 114.5 there): join on a shared transient, not the global grid.
   Check each join by fitting a grid on both sides and comparing where the next beat should fall;
   an off-beat hit 94 ms early sounds wrong. Splice with `../video-core/scripts/recut.py`.
5. If the person sends their own copy mid-build, align it to yours (an older master can be 10 dB
   quieter and a fraction of a second off), pad it so every film time holds, then re-cut.

Master to about -14.5 LUFS.

## Keep and change

- **Keep:** the whole screen, the product's fixed spot, one sentence per app, the planted line and
  its payoff on the lyric, the light following the day, dissolves, the song only, the lap, the
  promise as the last words.
- **Change:** the apps (three to five), the hours, the lines, the song, the closing promise, the
  device (a phone's home screen works the same way).

## A case: a translation helper

A menu bar app that translates whatever you type, in any app. Morning: work chat in English, one
reply sent. Noon: a notes list, "Call avó on Sunday". Afternoon: an email to a supplier in
Portuguese, written in English. Sunset over the wallpaper. Night, dark mode: a chat with a
grandmother, "See you Sunday, avó. I'm bringing the cake." in her own language, on the lyric. The
windows go; the app's icon laps the screen with a trail of light. "in every language you love." and
the URL.

## Learned from

Original method.
