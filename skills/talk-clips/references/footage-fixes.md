# Fixing the footage: call recordings, lip sync, soft video

A recorded video call, an old upload or a wide shot cropped to vertical all start soft, and a call
recording can also drift out of sync. This guide covers what holds, what does not, and what to ask the
user before spending their money or their time.

## Contents

- A speaker from a video call
- Lip sync drift
- Soft footage: ask before upscaling
- How much upscale: a partial blend
- Wide shots: make the softness a style
- Phone footage in HDR

## A speaker from a video call

A recorded call puts each person in a small box: about 766x430 inside a 1080p frame, with the host
app's branding around it. What holds and what does not, measured on a remote interview:

- **Horizontal, one speaker filling the frame:** a 2.6x blow-up, a little soft, fine on a phone. Add a
  light unsharp after the resize (`unsharp=5:5:0.6`), or offer an upscale (below).
- **No punch-ins on such a source.** Alternating framings to hide jump cuts cost more sharpness each
  time, and viewers notice the clarity changing. Hide jump cuts with morph cuts instead (`cutting.md`,
  Fillers and jump cuts).
- **Full-frame vertical of one speaker** is a 4.5x blow-up and smears (checked side by side with a
  native vertical clip).
- **Stacked halves** (the speaker on top, the other person below) are 2.2x and hold.
- Ask for each speaker's own recording (Zoom, Riverside and StreamYard keep one per person) before
  promising a full-frame vertical.
- When the speaker must fill a vertical frame anyway, a generative video upscaler holds where a plain
  zoom smears: Topaz Starlight Precise 2.5 on fal, 4x, about $0.08 a second, kept the face, glasses and
  lip movement natural and steady. Ask first (below).
- The call window floating over a blurred copy of itself reads as amateur. A layout that works: the
  speaker full frame when alone; for footage, one zoom-out into a stacked top panel while the footage
  slides up below, both speaker layers mapped to the same pixels so nothing jumps.
- A transcript someone "cleaned" can carry their errors (one had the guest's company name misspelled
  all the way through). Caption from the audio; use the document only to find the answers.
- On call footage, near-identical neighbouring frames are often the source (the speaker sitting still,
  the call app repeating frames). Trace each run back to the raw recording's frames before calling it a
  dropped frame.

## Lip sync drift

A call recording can drift. One had the picture about a third of a second ahead of the voice for four
minutes in the middle and was fine everywhere else; it showed only after delivery. Measure lip sync
across the whole recording before cutting:

1. Lips close just before "p", "b" and "m". Find each closure: the inner-lip gap over face height, per
   frame, with `swift ../video-core/scripts/faces.swift --lips frames/*.jpg` on a Mac (MediaPipe's face
   mesh elsewhere). A closed mouth reads under about 0.01.
2. For every transcript word that starts with p, b or m, take the closure nearest before it and note
   (closure time minus word start).
3. Take the median per minute. In sync it sits at about 0 to -50 ms. A stretch that sits far from it
   has drifted: the picture is ahead by the difference.

Fix a drifted stretch by delaying the picture only (each frame shown N frames late there), so the
sound, the cuts and the captions keep their clock. In the edit list, give each piece in that stretch
`"vdelay": 0.33` (seconds); `scripts/reframe.py` honours it.

Rebuild from the raw recording rather than patching the finished clip, so the earlier frames exist.
Decode each piece on its own with half a second of padding: one pass over the whole file dropped frames
across a ten-minute jump between two pieces. (`reframe.py` decodes in separate runs for this reason.)

## Soft footage: ask before upscaling

A soft or pixelated source (a call recording, an old upload): never upscale on your own. When you see
it, tell the user plainly ("this clip is a little blurry; want me to upscale it?") with the cost and
the wait, and run it only on their yes. Ask especially for long clips, which cost more and take longer:
about 50 to 80 minutes for a 100 to 160 s clip.

A paid upscaler like fal is prepaid and can run out mid-job: read the balance first and tell the user
before a long run.

Once they say yes:

1. Render the edit at the source's native size, with no captions or graphics.
2. Upscale it.
3. Check its frames still line up with the original (lip sync, frame count).
4. Add the captions and the end card on top.

Upscaled call footage reads clearly better on a phone. A free, local option is Real-ESRGAN
(github.com/xinntao/Real-ESRGAN, BSD-3-Clause; its ncnn-vulkan build runs on a Mac GPU). It smooths skin
and fine texture, so blend it the same way as below, and still ask before running it.

## How much upscale: a partial blend

A full generative upscale on a face can read as waxy "AI skin". Blending 40% of the upscale with 60% of
a plain Lanczos resize of the same native frame keeps the sharpness and loses the waxy look:

```
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 upscaled.mp4
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 native.mp4
ffmpeg -i upscaled.mp4 -i native.mp4 -filter_complex \
  "[0:v]scale=1080:1920:flags=lanczos,format=yuv420p[u];[1:v]scale=1080:1920:flags=lanczos,format=yuv420p[p];[u][p]blend=all_expr='A*0.4+B*0.6'" \
  -c:v libx264 -crf 14 -pix_fmt yuv420p blended.mp4
```

Both inputs must have the same frame count (the first two lines) or the blend drifts.

Let the user pick the amount from a full-frame grid: plain, 20, 30, 40, 65 and 100%. A face crop alone
hides how the whole frame reads. When you show the pick as a still, use the three-panel layout in
`qc.md` (A quality change as a still).

## Wide shots: make the softness a style

A wide shot cropped to vertical is too soft to show plainly. Make the softness a style, and use it big
(a hook, a payoff), not as filler:

```
python3 ../video-core/scripts/halftone.py seg/ ht/ --still 40                    # tune --cell and --gamma on one frame
python3 ../video-core/scripts/halftone.py seg/ ht/ --size 1080,1350 --cell 12 --colors 1A1410,7A3B1E,E0874A,F6E7D8
python3 ../video-core/scripts/dither.py wide.mp4 out/wide-dither.mp4 --dark "#1a1a1a" --light "#f4f4ef"
```

`halftone.py` turns the cut-out person (`seg/f` frames and `seg/m` masks from `cutout.swift`) into dots
in the brand's colours: dark cells empty, local contrast so a face still reads. `dither.py` dithers the
whole frame in two colours.

## Phone footage in HDR

iPhones record HDR by default. Dropped into a normal edit as it is, the clip looks washed out or
blown out next to everything else. Check every phone clip before cutting:

```
ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer -of csv=p=0 clip.mov
```

`arib-std-b67` is HLG and `smpte2084` is PQ (HDR10); `bt709` or nothing is already normal. Convert
the HDR ones first. On a Mac, Apple's built-in converter tone-maps to normal BT.709 and keeps the
size, vertical included:

```
avconvert --source clip.mov --preset Preset3840x2160 --output clip-sdr.mov
```

Tested in December 2026 on HLG test clips (landscape and vertical): out came H.264, BT.709, full
size. Look at the first real converted clip next to the original before converting the rest. Off a
Mac, an ffmpeg built with zscale can do it
(`zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p`;
not tested here, the Mac's ffmpeg has no zscale). Naomi Metzger's cookbook
(github.com/naomimetzger/cookbook) does the same check before every edit.
