# The shot list

What goes in the film, in what order, and how each photo is framed. The shape with its seconds is
in `../SKILL.md` (The shape); this page is the reasoning and the numbers behind each part.

## Contents

- Think like the organizer
- What must be on screen
- Framing
- The five moves
- The opening and the ending
- The plan to show the user

## Think like the organizer

The organizer wants to show that the event was impressive, that everything they put on happened,
that it was a success, and that the room had a good vibe with everyone taking part. Judge every
choice by one question: would they be proud to play this in a room full of the people in it?

That rules out the clever edit that leaves people out. A match cut that locks every meeting room on
the same screen at the end of the table is neat, and shows three or four people per room. In an
event film the people are the point.

## What must be on screen

- **Every team.** One photo per team, in the order they presented. Count the teams on screen
  against your list before you show the user anything. Do not show one team three times while
  others are missing: nobody notices the repeat, everybody notices their own team missing.
- **Every prize group**, so nobody feels left out: each cluster of handover photos gets at least
  one beat.
- **The prize itself, whole and held**, about 1.5 s: the trophy, gift card or certificate in one
  frame, nothing cropped. A tight crop that cuts the top off a trophy will come back as a note.
- **The vibe.** Two or three reactions (the host on the mic with people applauding, someone
  walking up to cheers, a laugh) placed between the handovers.
- **No text but the event's own logo.** No chapter words ("Build", "Pitch", "Win"), no captions,
  no names. Every on-screen fact would need a source; the photos carry the story.

## Framing

- **Whole rooms.** Frame each photo at its full width, on all its faces:
  `pf.room_shot(id, start, end)` uses `pf.room_crop`, which keeps every face (and the space above
  them) in a 16:9 slice. Only when the people need more height than that slice gives does it keep
  the height and blur the sides (at most about 22% of the width blurred). A slow push of 1.0 to
  1.06 over the shot keeps it alive.
- **Tight crops are for tiles, not shots.** `pf.box_around` (the smallest box of an aspect that
  holds every face, with room for bodies) is for grid tiles, pairs and prints.
- **One grade for the set.** Pitch rooms under warm tungsten and award rooms under daylight must
  look like one day. photofilm grades every photo the same way: a partial grey-world white balance,
  exposure pulled toward one median, a gentle S-curve, a touch of cool in the shadows. A burst
  shares the grade of its first photo, or it flickers.

## The five moves

Full-frame cuts on the beat carry the film. On top of them, one move per section stops it reading
as a slideshow. Columns and grids are what make a set of photos look like a video.

| Move | Section | Rhythm | Use it when |
|---|---|---|---|
| Burst as stop-motion | awards, building | one photo per eighth note | three or more photos from one spot, seconds apart |
| Side-by-side pair | building, pitches | two halves, two frames apart | tall photos, or two rooms at once |
| Grid of everyone | after the pitches | one tile per sixteenth | always: it is the "everyone" shot |
| Prints falling | before the end | one print per beat | always: it builds to the group photo |
| Phone pan as the sweep | pitches | a speed ramp, about 2 s | a clip panning across the room |

### Bursts as stop-motion

Consecutive photos from one spot (a handover, a cheering table) aligned on the room so the people
move and the room stays still: one photo per eighth note, a camera-shutter tick on each. Viewers
read it as fast movement, and it is the move people remember. Zoom the burst until every aligned
photo still fills the frame. If one photo was taken zoomed in (the alignment prints a scale far
from 1, such as 1.24), split the burst: put that photo in a pair of its own, and the jump reads as
a punch-in on the beat.

### Side-by-side pairs

Two photos as halves of the frame. Each slides in, one from the top and one from the bottom, with
an ease-out, two frames apart, then both drift slowly in opposite directions while they hold.
Halves fit a portrait photo almost whole. Thirds look busier and cut people off at the edges:
use halves. Slide them in over the previous shot, never over black.

### The grid of everyone

All the teams as tiles at once. A 5 x 3 grid with 8 px gaps holds 14 tiles around the centre; a 4 x 3 holds 11.
Each tile is cropped on its standing presenters. Tiles pop in on sixteenths in a shuffled order;
the brand's symbol (not the wordmark, whose letters crop badly at tile size) lands in the centre
tile last. Hold the full grid at least a beat after the symbol lands. Fade the grid's dark ground
in from the previous shot: a cut to black before the first tiles reads as a glitch and fails the
black-frame check. Fewer teams: pick a grid whose cells minus one match the teams (3 x 3 for 8),
or fill spare cells with crowd photos.

### Prints falling onto a table

The day's best photos as prints with a white border and a soft shadow, dropping one per beat (each
lands from 1.22x to 1.0 and settles a little) onto a blurred, darkened photo of the room. The group
photo lands last, then opens to full screen, its border going off the edges, and ends exactly on
the framing of the next shot, so the cut is invisible. Choose prints that are not already in the
film, or the ones people will want to see twice.

### A phone pan as the sweep

There is no drone, but a phone pan from a presenter across the judges to the audience does the
same job. Speed-ramp it: slow on the presenter, fast across the judges, slow again on the crowd,
through a monotone time map (it never runs backwards), with source frames blended in proportion to
the speed so the fast part has natural motion blur.

## The opening and the ending

- **Open on the event's own poster** and push into it about one fixed point, accelerating, with
  motion blur on the last frames, so its wordmark lands exactly where the clean logo's wordmark
  sits on the next card. Cut to the official logo on black. The maths is in
  `building-the-film.md`. No poster: open on the venue sign or the door, and cut to the logo.
- **End on the group photo**, then the same logo card on the music's final hit, with the crowd's
  applause fading under it so the card is never in dead silence.

## The plan to show the user

Write the shot list in beats from the drop, with ids, and the counts at the top. For an invented
student hackathon with 12 teams and 5 prizes:

```
Music: take B (feel-good, 120 BPM, drop at 4.0 s), lengthened by 1 bar to 38 s
Teams on screen: 12 of 12. Prize groups: 5 of 5. Prize whole: beat 33, 1.5 s.

intro      poster push-in (1), logo card
0          the drop: the hall, whole room (4)
0 to 10    building: 5, 6, pair 17 + 18, 9, 12, 14, 21
10 to 26   pitches: Team 1 (40) ... Team 12 (108); the phone pan at 18 to 22
26 to 31   the grid: 12 team tiles + 2 crowd tiles, symbol last
31 to 50   awards: burst 88-93, prize whole (86), first prize (94), cheer (90), second (95) ...
50 to 60   prints: 7, 33, 52, 71, 99, then the group photo (112) opens
60 to 68   group photo, logo card on the final hit
Left out: 23 (no-photo lanyard), 57 (child, no consent). Hidden face: 61 (passer-by).
```

Show it with the sheets of the chosen photos, and wait for a yes before building.
