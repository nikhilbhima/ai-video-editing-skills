# Reading the photos

Before any plan, know every photo in the folder. The film's promises (every team, every prize
group) are only as good as this list.

## Contents

- Get the folder
- Ingest
- Read every photo
- Group the pitches by team
- List the prize groups and the vibe
- Faces and closed eyes
- The consent pass
- Phone clips

## Get the folder

- Ask for a local folder or a zip. A shared cloud folder that is not public usually answers a
  scripted download with an access error: ask the user to download it themselves (most drives zip a
  folder on download). Never sign in to the user's accounts for them.
- A subfolder added later needs its own download. Ask whether more photos are coming before you
  number the set: the ids are fixed once the film script uses them.
- Leave the originals untouched. Everything below works on copies inside `<film>/work/`.

## Ingest

```
python3 scripts/ingest.py <photos> <film>
```

What it does (the docstring has the details):

- **Duplicates.** Chat exports and AirDrop leave copies under new names; in a folder collected from
  several phones, expect a third or more of the files to be copies. A 16 x 16 difference hash finds
  near-matches and keeps the largest of each. Two photos whose EXIF times differ are never treated
  as copies, so every frame of a burst stays. `--dupe-bits 10` loosens the match (default 6 of 256
  bits). The dropped names are listed in `work/photos.csv` next to the photo kept.
- **HEIC.** Converted with macOS `sips` (or the `pillow-heif` package, if installed). Some files
  named `.jpg` are really HEIC (`ftyp` in bytes 4 to 8); the script checks every file's bytes.
- **Upright, in sRGB.** Each photo is turned upright from its EXIF orientation and converted to
  sRGB from its colour profile, because OpenCV ignores both.
- **The order of the day.** Sorted by the EXIF time with sub-seconds. A photo with no EXIF time is
  placed by its file time and flagged `mtime` in the list: check where it landed on the sheets.
  Two cameras with clocks set differently interleave wrongly: find one moment both caught (the
  first prize handover) and shift one camera's times.
- **Ids.** The photos are written as `work/full/1.jpg`, `2.jpg` ... in that order: upright, full
  size, quality 95, no metadata. These ids are what the film script and `photofilm.py` use, so the
  script refuses to renumber a set that already exists (`--force` only before `film.py` exists).
- **Sheets.** `work/sheets/photos-01.jpg ...`: 24 photos a sheet, each labelled with its id and
  time. `--per-sheet` and `--tile` change the layout.
- **Clips.** One frame a second (at most 60), tiled into `work/sheets/clip-<name>.jpg`.

## Read every photo

Open every sheet, then the full photo wherever a thumbnail leaves a doubt. Write
`<film>/work/list.md` with these headings, ids under each:

```
Poster or venue:     1 (poster, wordmark at x 640 y 1180 w 520 h 130), 2 (the door)
Building:            5, 6, 9, 12 ...
The hall, wide:      4, 31
Pitches:             Team 1 (Lantern): 40, 41   Team 2 (Tidepool): 47 ...   (in presenting order)
Judges:              38, 62
Prize handovers:     First prize: 88-93 (burst)   Second: 95, 96   Best design: 99 ...
Crowd reactions:     44 (applause), 71 (laughing), 90 (cheering the walk-up)
The prize itself:    86 (trophy and gift card, whole)
Group photo:         112
Bursts:              88-93 (handover, one spot), 101-104 (cheering)
Tall photos (pairs): 17 + 18, 63 + 64
Clips:               pan.mov 3 to 9 s: presenter to judges to audience
Leave out:           23 (no-photo lanyard), 57 (child, no consent), 74 (shut eyes)
```

The team names above are placeholders for an invented student hackathon. Use the event's own
names only in your notes; they never go on screen.

## Group the pitches by team

One photo per team is a promise, so group carefully:

- **Clues:** the same clothes, who holds the mic, the slide on the screen behind them, the people
  standing together at the front.
- **Time gaps:** the `gap_s` column in `work/photos.csv`. Photos of one team come seconds apart; a
  gap of a few minutes is usually the next team walking up.
- **The running order:** if the organizer has one, match your groups to it and count. If not, ask
  the user to confirm your count before planning ("I see 12 teams presenting; is that right?").
- A team with no clear pitch photo still needs a beat: use its building photo or its tile in the
  grid, and tell the user which team that is.

## List the prize groups and the vibe

- **Prize groups:** every cluster of handover photos (trophies, certificates, gift bags, each
  team or person called up). Each gets at least one beat, so no winner feels left out.
- **The prize itself:** a photo with the trophy, gift card or certificate whole in frame. Note
  which one shows it whole (the top of a trophy is the first thing a tight crop loses).
- **The vibe:** the host on the mic with people applauding, someone walking up to cheers, a laugh.
  Two or three of these between handovers sell the day better than another trophy.

## Faces and closed eyes

```
swift ../video-core/scripts/eyes.swift <film>/work/full/*.jpg > <film>/work/eyes.txt
awk '($6 >= 0 && $6 < 0.15) || ($7 >= 0 && $7 < 0.15)' <film>/work/eyes.txt
```

- `eyes.txt` has one line per face: `id.jpg x y w h left right`, the box in full-size pixels and
  each eye's openness (eye contour height over width; about 0.3 and up is open, under 0.15 is a
  flag, -1 means the eye was not found). It runs on the machine with Apple Vision; compile it once
  (`swiftc -O eyes.swift -o eyes`) for big sets.
- The `awk` line prints the flags. **Look at every flagged face yourself:** a laughing squint is
  fine, shut eyes are not, and a face looking down at a trophy can read as asleep. Run the check
  even when the sheets look fine: shut eyes are easy to miss at thumbnail size.
- A photo you love with one shut-eye face: choose another photo of the same moment (bursts often
  have one), or frame it so that face is not the focus. Do not swap faces between photos.
- The same file feeds the framing: `photofilm.py` reads `work/eyes.txt` to frame whole rooms on all
  their faces (faces smaller than 2.2% of the photo's height are ignored there).

## The consent pass

With the user's answers from the interview:

- Find every no-photo person, every child without a guardian's yes, and every face you are unsure
  of. Note the ids under "Leave out" or hide the face.
- To hide: `python3 scripts/blurfaces.py <film> --show 23` draws every face numbered in
  `work/faces/23.jpg`; look, then `python3 scripts/blurfaces.py <film> 23:2` (face 2) or `23:all`.
  A face Vision missed (in profile, small, turned away) takes a box: `23:box=x,y,w,h`.
- The script keeps the untouched photo in `work/orig/` (`--undo 23` puts it back) and deletes the
  cached plates for that photo, or the film would keep showing the old pixels. Hide faces before
  the first render when you can.
- A photo that only works with a hidden face in the centre of it is better left out.

## Phone clips

- Read each clip's sheet. The one worth most is a **pan**: from a presenter across the judges to the
  audience. It becomes the sweep in the pitches (`building-the-film.md`, The phone pan).
- `pf.Video` reads numbered frames at the film's size. Extract them cropped to 16:9:

```
mkdir -p <film>/work/clips/pan
ffmpeg -i pan.mov -vf "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080" \
  -q:v 2 <film>/work/clips/pan/%04d.jpg
```

- A clip's own sound can be the best applause in the film: keep the file for the mix.
