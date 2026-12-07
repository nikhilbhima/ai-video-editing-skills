---
name: event-recap
description: Use when someone wants a recap film, highlight reel or aftermovie of an event from its photos (a hackathon, meetup, conference, workshop or launch night). Makes a 30 to 40 s film cut on the beat that shows every team and every prize group, the crowd's reactions and a grid of everyone, from a folder of photos and a few phone clips. Not for clips cut from recorded talks (talk-clips) or a product launch film (product-film).
license: MIT
compatibility: Needs the video-core skill, ffmpeg and Python 3.10+ with numpy, opencv-python and Pillow. The face and closed-eye check (eyes.swift) needs macOS 12+ with the Xcode command line tools. No browser and no Remotion licence.
metadata:
  kind: style
  engine: python
  status: draft
  preview: ""
  example: ""
  learned-from: "original"
  author: "nikhilbhima"
---

# Event recap

A 30 to 40 s film made from an event's photos and two or three phone clips: no drone, no gimbal,
no crew. It reads as a video, not a slideshow: full-frame cuts on the beat, with one move per
section (bursts as stop-motion, side-by-side pairs, a grid of everyone, prints falling onto a table,
a phone pan as the sweep). It is made for the organizer to show in a meeting or post, so every
team and every prize group is on screen. It is not for clips cut from recorded talks (use
`talk-clips`) or a product launch film (use `product-film`).

The engine is `../video-core/scripts/photofilm.py`: Python, OpenCV and ffmpeg, no browser. It needs
no Remotion licence. A 35 s 1080p film with about 60 shots renders in about five minutes on an
8 GB laptop, so a new cut after notes takes minutes.

## Before you start

Read `../video-core/SKILL.md` first. It holds the rules every style follows (ask before installing
or spending, true facts only, check every cut, never post for the user), the plan, the sound and
the finish. If `video-core` is not installed next to this skill, stop and tell the user to run:

```
npx skills add nikhilbhima/ai-video-editing-skills --skill video-core
```

Paths below are relative to this skill's folder. `<film>` is the folder you make the film in.

## What you need from the user

- **The photos and clips** as a local folder or a zip. A private shared cloud folder usually
  refuses a scripted download: ask the user to download it (most drives zip a folder for you).
  A subfolder added later needs its own download.
- **The event's own logo** (PNG with transparency or SVG), and the symbol alone if the brand has
  one (it goes in the centre of the grid; a wordmark crops badly in a tile). Default: the logo only,
  and the grid's centre tile shows it small.
- **The running order and the winners**, if the organizer has them: the teams in the order they
  presented, and who won what. Default: read them off the photos and ask the user to confirm the
  counts.
- **Where it plays**: a meeting room screen, a post, the next event's big screen. Default: 16:9
  1080p, 35 s.
- **The music**: a track they have the rights to, or make takes (see
  `references/music-and-pacing.md`). Default: a feel-good track with live drums, handclaps and a
  bright guitar riff.
- **Consent**: the event's photo policy, anyone who asked not to be shown, any children in the
  photos. Ask this every time (next section).

## Consent and privacy

The film shows real people, many of whom never agreed to be in a video. Before you build:

- **Ask before posting faces.** Ask the user whether attendees agreed to photos being shared (in the
  sign-up terms, a sign at the door, or by asking). If nobody knows, the film can still be made for
  the people who were there, but say so before it is posted anywhere public.
- **Honour no-photo requests.** If the event used a lanyard colour, a sticker or a list for "no
  photos", find those people on the contact sheets. Leave their photos out, or hide their faces with
  `scripts/blurfaces.py`.
- **When unsure, blur.** A face you cannot place, a passer-by, a screen showing private
  information: hide it or leave the photo out.
- **No children without a guardian's yes.** Leave them out or hide their faces.
- **Keep the photos on the machine.** The face and eye checks run locally (Apple Vision). Do not send
  attendees' photos to online services (upscalers, generators, cloud editors) without the user's
  yes. `scripts/ingest.py` writes the working copies without metadata, so no location data travels
  with them.
- **No names or captions on people** unless they agreed. The style puts no text on screen anyway.

## The shape

The default: 36 s at 120 BPM (one beat = 0.5 s), the drop at 4.0 s. Every time after the drop is
counted in beats from it, so lengthening the music by whole bars only moves the shots.

| Time | Beats from the drop | On screen | Sound |
|---|---|---|---|
| 0.0 to 3.0 s | -8 to -2 | The event's poster, pushing in faster and faster, motion blur on the last frames | quiet intro; a whoosh peaking on the cut |
| 3.0 to 4.0 s | -2 to 0 | The event's logo on black | a reverse swell into the drop |
| 4.0 s | 0 | The drop lands on the first photo: the whole room | the drop, 20 to 35 dB over the intro |
| 4 to 9 s | 0 to 10 | People building: one photo per beat or two, one side-by-side pair | |
| 9 to 16 s | 10 to 24 | The pitches: one photo per team in presenting order; the phone pan across judges and audience | |
| 16 to 18.5 s | 24 to 29 | The grid of everyone: tiles on sixteenths, the symbol last | a soft tick per tile |
| 18.5 to 28 s | 29 to 48 | The awards: bursts as stop-motion, every prize group, the prize whole for 1.5 s, two or three crowd reactions between | a shutter tick per burst photo; applause from here to the end |
| 28 to 32 s | 48 to 56 | Prints falling one per beat; the group photo lands last and opens to full screen | a light thud per print |
| 32 to 34 s | 56 to 60 | The group photo, full screen, pushing in slowly | applause |
| 34 to 36 s | 60 to 64 | The logo card on the music's final hit | the final hit; applause fading under the card |

About 60 shots in 35 s: an average shot is a beat or a little more. More teams than beats: add
whole bars to the music, never drop a team.

## Steps

1. **Check the machine** as `../video-core/SKILL.md` says: Python 3.10+, numpy, opencv-python,
   Pillow, ffmpeg; `swift` on macOS. Ask before installing anything.
2. **Ask** for what is listed above, including the consent questions.
3. **Ingest the folder**: `python3 scripts/ingest.py <photos> <film>`. It drops duplicates, turns
   HEIC into JPEG, stands every photo upright, sorts by the time each was taken and writes
   `<film>/work/full/1.jpg ...`, a list (`work/photos.csv`) and numbered contact sheets.
4. **Read every photo** on the sheets and write `<film>/work/list.md`: the poster or venue, building,
   each team's pitch, the judges, each prize handover, crowd reactions, the prize, the group photo,
   bursts, tall photos, clips (`references/reading-the-photos.md`).
5. **Check every face**: `swift ../video-core/scripts/eyes.swift <film>/work/full/*.jpg > <film>/work/eyes.txt`,
   then look at every closed-eye flag yourself. Hide the faces the consent answers require with
   `scripts/blurfaces.py`.
6. **Pick the music** for its shape: quiet intro, big drop, steady middle, one final hit. Measure it
   with `../video-core/scripts/shape.py` and `../video-core/scripts/beatgrid.py`; lengthen it by
   whole bars with `../video-core/scripts/recut.py` (`references/music-and-pacing.md`).
7. **Plan and wait for a yes.** Show the user the shot list in beats (`references/shot-list.md`),
   with the counts ("teams on screen: 12 of 12, prize groups: 5 of 5"), the music and any cost, as
   the core flow says. Do not build before the yes.
8. **Build** `<film>/film.py` on `scripts/recap.py` and photofilm (`references/building-the-film.md`).
   Render stills every 8 frames, make a sheet with `../video-core/scripts/sheet.py`, look at it,
   fix, repeat.
9. **Render** the picture, then the sound: a timeline JSON written by `film.py`, through
   `../video-core/scripts/mix.py`, `mixcheck.py` and `master.py` (same folder), the mix laid on the
   silent picture with `--audio` (`references/music-and-pacing.md`).
10. **Check** (below), then show the user the cut. Notes become edits to `film.py` and a new render.
11. **Deliver** the files (`../video-core/scripts/deliver.py`, plus the meeting-room file in
    `references/music-and-pacing.md`). The user posts; you never do.

## Keep and change

- **Keep:** every team and every prize group on screen; whole rooms framed on all their faces; no
  text but the event's own logo; full-frame cuts on the beat with one move per section; the quiet
  intro into a big drop; the beat clock counted from the drop; a closed-eye check on every face.
- **Change:** the length (30 to 40 s, more bars for more teams), which moves appear (a set with no
  bursts skips them), the music, the grade's strength, the grid's size, the event's logo and
  symbol.

## Checks

On top of the core finish checks in `../video-core/SKILL.md`:

- Teams on screen equal the team list; prize groups on screen equal the handover list.
- The prize is whole in frame (the top of a trophy too) for at least 1.5 s.
- Every chosen photo went through `eyes.swift`; every flag was looked at; no shut eyes remain.
- Every no-photo person is absent or hidden; no child's face without a guardian's yes.
- No text on screen but the logo.
- `../video-core/scripts/clipqc.py`: black frames and a still picture only on the logo cards.
- Stills every 8 frames (or `filmsheet.py`) for the whole cut, looked at.
- The drop lands on the first photo (`onsets.py --low` on the master).
- `mixcheck.py`: no effect buried; the master at -14 LUFS with the true peak under -1.5 dBTP.

## Known limits

- The face list and the closed-eye check need macOS (Apple Vision). Elsewhere there is no
  `eyes.txt`: whole-room framing falls back to the middle of each photo, and you check eyes by
  looking at the sheets.
- Built and tested for 16:9. `pf.Video` zooms about the centre of a 1920 x 1080 frame, and a
  portrait phone clip must be cropped to 16:9 frames before use. A vertical cut needs its own
  framing rules.
- Bursts need texture to align on (at least 25 matched points). In a dark room or a moving crowd the
  alignment is weak, `align` says so, and the burst should become plain cuts.
- The duplicate check misses copies that were cropped or filtered; look for repeats on the sheets.
- Nothing knows who is who: grouping photos by team is your reading of the sheets, confirmed by
  the user.

## Learn more

- `references/reading-the-photos.md`: ingesting the folder, reading every photo, grouping by team,
  the face and closed-eye check, the consent pass, phone clips.
- `references/shot-list.md`: thinking like the organizer, framing, the five moves and when to use
  each, the opening and the ending, the plan to show the user.
- `references/building-the-film.md`: the film script on `recap.py` and photofilm, each move with
  its numbers, the poster push-in maths, rendering and checking.
- `references/music-and-pacing.md`: picking a take for its shape, lengthening by whole bars, the
  cut rate, the effects, the mix and the delivery files.
- `scripts/ingest.py`, `scripts/blurfaces.py`, `scripts/recap.py`: this skill's own tools. Shared
  tools live in `../video-core/scripts/`.
