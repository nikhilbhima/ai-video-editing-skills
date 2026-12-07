# Finding the clip and planning it

Most talk clips that miss do not miss on tools. They miss because the edit started before anyone
agreed on the story. This guide covers the plan: the bar, the study, the storyboard, finding the
stretch, the hook, the ending and the rights.

## Contents

- The bar
- Plan before any render
- Finding the stretch
- Three hooks for a paid placement
- Picking the ending
- Measuring the brand's own ending
- Rights

## The bar

The clip should look like a professional editor cut it by hand. Not a beginner's cut, not an
AI-generated one. Restraint is fine: a light edit with a strong line beats a busy one.

- Real footage, clean captions, a few punch-ins, a grade and good sound beat generated objects that
  read as AI.
- A literal object for a spoken noun gets dropped. A glass 3D coffee cup built in three looks for the
  word "coffee" added nothing: the speaker's words already carry the line.
- More effects is never the fix for a cut that misses. Cutouts, grids, glass, 3D, halftone and a globe
  stacked on one clip read as overdone, and each cut built that way gets judged as a finished video,
  never as a plan.

## Plan before any render

Do these three steps in order. Each one is approved before the next.

1. **Study.** Watch or transcribe the whole source: the full episode, not only the published clip.
   Write down:
   - the story in two sentences;
   - the payoff line (the joke, the twist, the number);
   - the best five lines, with their times;
   - what the viewer should feel at each one.

   Word times for the whole episode:

   ```
   ffmpeg -i episode.mp4 -vn -ac 1 -ar 48000 episode.wav
   python3 ../video-core/scripts/words.py episode.wav                       # free, whisper.cpp
   python3 ../video-core/scripts/words.py episode.wav --engine elevenlabs   # paid, Scribe
   ```

   Study the references the user sent for their idea and pacing, not only their look. When the user
   shares 3 to 5 reels by one editor as the target, write that style down as numbers you can check a
   cut against: fonts, colours, caption size and words on screen at a time, the cut pace (for example
   "a cut every 1.5 to 2 s"), the ease ("ease-out 0.3 s"), the music level under the voice ("-12 dB"),
   transitions, sound design.

   ```
   python3 ../video-core/scripts/study.py "<reel url>" refs/          # contact sheet, cuts, loudness
   ```

   For sound-effect hits and the voice level per reel, rea-video
   (github.com/JuneYaooo/rea-video, Apache-2.0) splits the stems and lists the hits. Ask before
   installing it, install it for the study and remove it afterwards: its separation models take about
   216 MB. Trust its measured parts (cut times, hits, tempo, stem levels), not its guesses about how a
   film was made.

2. **Storyboard.** Beat by beat:
   - the seconds and the words said;
   - what fills the frame;
   - the one move or graphic, and which layer it sits on (behind the head, behind the body, or in
     front);
   - the sound.

   One picture per beat: a still from the source or a rough frame. Pick one visual idea per beat. The
   storyboard is where "too many effects" gets cut, before it costs a render. Show the raw source frame
   too, with the decision on the set (real set or cut-out, see `cutout.md`). Name the ending. Every
   fact on a card carries its source. Send it inside the plan message from `../video-core/SKILL.md`,
   with every tool and cost, and wait for a yes.

3. **Edit** against the approved storyboard. On each note, change only what the note is about.

When several cuts built straight from "edit it" keep missing, stop building. The plan was skipped;
the next cut does not need more effects. Go back to step 1.

## Finding the stretch

- A published short is often cut from a longer episode and upscaled with captions burned in. Find the
  source (same title, same set) and cut from it at its best quality.
- Check where the published short ends. It often stops before the payoff. A recut built around the
  payoff beats any amount of polish on the setup.
- The hook is a line the speaker already says. Open on it, even when it comes from later in the talk,
  then let the setup run.
- Prefer one continuous stretch with the pauses shortened over a montage of picked sentences. It sounds
  like a person talking, not a supercut (`cutting.md`).
- Pick a stretch with three things: a hook line, a payoff, and a sentence the speaker really finishes
  (Picking the ending, below).
- The first time a speaker appears, put their name and role on screen once, small, for 2 to 3 s.
- Cut any line that talks to someone who is not in the clip: "like you said", "as you mentioned", a
  first name. With the host cut out, it points at nobody. Search the kept words for them before
  rendering.
- Whether to remove "um", "you know" and stutters: transcribe three of the brand's own posted clips
  and count. A channel with none in about a thousand words wants them all out.

## Three hooks for a paid placement

For an ad, cut three hooks onto one body:

- three lines the speaker really says, each 3 s or less, each a different reason to stay (a number, a
  fear, a surprise);
- the same bridge line after each;
- the same body and end card.

Render them as one composition with the hook as a prop. Deliver `hook-a`, `hook-b` and `hook-c` with
one line on what each one tests.

## Picking the ending

An abrupt ending is the note that comes back every time. A clean ending takes three things: a sentence
the speaker really finishes, the picture showing them finish, and an end card that lands with the music
(the end card is built in `cutting.md`).

**A closing line, not a line they carry on from.** On a line the speaker runs straight on from, the
pitch never falls, and the cut sounds like an interruption. Look for a line whose pitch falls and
settles, with a real pause after it ("And that's why we built it." in a founder podcast; "That's what
this is for." closing a conference talk). Measure the pitch at each candidate.

**A full stop in picture as well as sound.** Viewers see at once when a speaker is cut off mid-thought.
A line whose pitch falls still fails if the next frame shows the lips opening for the next word, or
the source cuts to the other person at once. Scan the episode for places where the speaker finishes and
the picture stays on them:

```
ffmpeg -ss 1210 -t 40 -i episode.mp4 -vf fps=8 -q:v 3 lips/%05d.jpg
swift ../video-core/scripts/faces.swift --lips lips/*.jpg > lips.txt
```

Each line is `path x y w h inner outer`. An inner opening under about 0.01 is a closed mouth; while
talking it runs about 0.03 to 0.12. Use the face boxes to tell which camera and which speaker each frame
shows. The mouth should close and stay closed on screen for 1 s or more. An audio preview cannot show
this: show the user the picture.

**The surest ending is where the conversation ends:** a thank-you, a handover, a handshake. One founder
podcast clip ended on the episode's own closing lines ("...and that's what we're building next. So,
thank you."), the speaker smiling, then the source's wide shot of the two shaking hands. The other
person's reply plays, uncaptioned. A 9:16 window cannot hold a face and a handshake that moves across
the frame: pan the crop between two positions like an operator would (`--overrides` keys in
`scripts/reframe.py`), with the face in frame throughout.

## Measuring the brand's own ending

Before building an ending, measure the brand's own on two of their posts: the brightness every 0.1 s
and the sound level after the speaker's last word.

```
ffprobe -v error -f lavfi -i "movie=post.mp4,fps=10,signalstats" \
    -show_entries frame_tags=lavfi.signalstats.YAVG -of csv=p=0 > brightness.txt
ffmpeg -hide_banner -nostats -i post.mp4 -af ebur128 -f null - 2>&1 | grep " t: " > loudness.txt
```

A typical brand ending measured this way: a cut about 0.1 s after the last word to a silent, 5 s
animated logo (the mark large and glowing, shrinking as its outline draws in, the wordmark resolving
from a blur, a slow push-in, a fade). When the logo file itself is not available, rebuild it from the
official logo files on its measured timing, and tell the user it is a rebuild.

Measure each orientation on its own. One brand's 16:9 ending was laid out separately (the logo about a
quarter of the frame's width and centred, the line under it a fifth of the logo's width, a stronger
push-in), not the 9:16 one scaled. Older posts can carry an older ending: copy the current one.

## Rights

The clip belongs to whoever posted the episode. Editing it for them is fine; re-posting it as your own
is not. Stock clips marked "Restricted" (Mixkit, for example) and free-plan generated audio
(ElevenLabs' free plan, for example) are not for a company's published post: swap them before it ships.
The licence rules for every tool are in `../video-core/SKILL.md`.
