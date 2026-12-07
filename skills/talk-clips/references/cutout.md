# Cutting the speaker out

Most premium podcast edits rest on one move: the speaker cut out from the background, so words, grids,
colour and 3D can sit behind and in front of them. Use it as a hero move for one or two lines, not the
whole clip. A speaker cut out onto black for 50 seconds, with a graphic on every line, reads as
overdone. Keep the real set most of the time.

## Contents

- Real set or cut-out
- The free Mac pipeline
- Framing a cut-out speaker
- Keying against the empty set
- Pitfalls
- In the engine

## Real set or cut-out

Decide from the source frame, at the storyboard, with the raw frame shown to the user.

- A clean set stays. It reads as a real editor's cut.
- A set that carries another brand goes: a conference sponsor wall, a logo behind the speaker's head, a
  loud colour that belongs to someone else. Cut the speaker out onto the brand's own set for the whole
  clip.
- Show the raw frame every time. A real-stage cut approved from storyboard stills came back once the
  sponsor logo and a pink wall showed in the render: the raw frame had never been shown.

## The free Mac pipeline

```
ffmpeg -ss 155.4 -t 12 -i talk.mp4 -vf "crop=608:1080:656:0" -q:v 2 seg/f/%05d.jpg
swift ../video-core/scripts/cutout.swift seg/f seg/m               # Apple Vision, about 0.2 s a frame on an M1
zsh ../video-core/scripts/cutout.sh seg person.mov 24000/1001      # transparent ProRes 4444
```

`cutout.sh` smooths the mask (a 3-frame blend, 1 to 3 px of erosion, a soft blur). That hides edge
flicker and the bright halo of a window behind the head. Re-running `cutout.swift` skips masks that
already exist, so a long run can be stopped and resumed.

Off a Mac: rembg (github.com/danielgatis/rembg, MIT) frame by frame, or a paid video background
remover.

For footage too soft to show plainly, the cut-out can become halftone dots in the brand's colours
(`footage-fixes.md`, Wide shots).

## Framing a cut-out speaker

- A seated speaker cut out onto a plain set: frame from the head (its top about 22% down) to the belt,
  and fade the lap to black. A full seated body with no stage around it reads oddly.
- A word set behind the head: see `graphics-and-captions.md`, Type cards and a word behind the head.

## Keying against the empty set

A locked-off camera gives a better cut-out for free: key against the empty set. An ML matte (Apple
Vision, rembg) drops thin and blurred things near the edge: a headset mic's tip and boom, fingers in
motion blur, a clicker, the end of a wristband. A conference camera rarely moves, so the set behind the
speaker can be rebuilt exactly.

1. **A clean plate per camera stretch.** For every pixel, take a robust mean over the frames where the
   matte (dilated about 60 px) says nobody is there, in two passes (the second drops samples far from
   the first mean). Keep each pixel's sample count and spread; a pixel the speaker always covers stays
   unknown. Cameras shift between stretches (about 3 px) and drift within one (about half a pixel), so
   build one plate per stretch, and align each frame to it by phase correlation on high-contrast set
   detail (logos, signage).
2. **Keep the ML matte as the floor and only add to it.** Near its edge, add what differs from the
   plate: project (frame minus plate) onto (speaker colour minus plate) for a soft alpha. Pieces away
   from the body stay only if they touch it, enter from the frame's edge, or are sizeable and
   colourful. A thin colourless sliver is the set.
3. **Solve the edge colours against the plate.** Foreground F = (a(C - (1-a)B) + l*F0) / (a*a + l),
   where C is the frame, B the plate, a the alpha, F0 the nearby solid speaker colour and l a small
   weight pulling toward it. Extend solid colour into the soft rim, and pull the set colour's spill (for
   a magenta wall: subtract min(r, b) - g). Otherwise the rim carries the old set onto the new one, as a
   pink rim around the face on black.

## Pitfalls

- Set letters the speaker's arm always covers have no plate there and key in as white specks by the
  shoulder. Allow logo pixels into the plate right up to the matte, and treat bright colourless set
  pixels as set.
- A drift tolerance taken from the plate's local range made a dark suit read as wall and punched dotted
  holes along it. Cap the tolerance, and trim only the soft rim.
- Check the hard spots at 1:1 on the new background, before and after: the mic, the fingers, the hair
  (`qc.md`, Layers measured alone).

## In the engine

- Remotion: `<OffthreadVideo src={staticFile("person.mov")} transparent />`. Without `transparent` the
  alpha turns black.
- HyperFrames plays footage in a browser, which does not play ProRes. Convert the cut-out to WebM with
  alpha first: `ffmpeg -i person.mov -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 24 person.webm`.
- Layer order for a word behind the head: the set, the word, the cut-out speaker, then captions and
  keywords on top.
