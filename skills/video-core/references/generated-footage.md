# Generated footage around one exact hero

For a short brand film where generated worlds surround one object that must stay exact: a logo, a
mark, a product. Read `tools.md` (Images and generated video) first, and ask before every paid run.
`CORE` is the video-core folder.

## Contents

- The rules
- Pick an idea anyone gets without explaining
- Know the brand's own pictures first
- Worlds: one master still, every variant an edit of it
- The hero: build it, never let a model draw it
- A timelapse from stills
- Motion without a video model
- Motion with a video model
- Sound for a reveal
- Checks
- When the budget runs out
- What the official guides say

## The rules

- **Models never draw UI, text or logos.** They garble them, and they redraw text on every frame.
  Every word, screen and mark comes from the real files and goes on top in the picture engine.
- **The hero never changes between shots:** same outline, same place, same size. Viewers notice a
  hero that drifts (Coca-Cola's 2025 AI truck had a different number of wheels from scene to scene,
  and people counted them). Generated media builds the world; the hero comes from the brand's own file.
- **No famous people**, real or lookalike.

## Pick an idea anyone gets without explaining

A concept that needs a sentence of explanation (a sync-conflict model, a file format)
loses a viewer outside the field. Prefer one object and one change: the same teapot through the
ages, a bell that rings on every era's beat. Test it by describing the film in one line to someone
outside the field. Ask whether any other brand could run it.

## Know the brand's own pictures first

Before designing the hero, look at how the brand already shows itself: its site's title, its blog and
social art, its press photos. A bakery that calls itself "the neighbourhood oven" and draws a brick
oven in its logo wants that oven as its hero, not a generic storefront; a generic hero reads as lazy.
Use the brand's own symbol, built from its files.

Match the brand's tone too. A serious brand avoids imagery that could read badly for it: buildings
collapsing read as a disaster, crashes read as failure. Show the passing of time through growth,
crowds, weather and silence instead. This is a judgement about tone, not a ban: a playful brand, a
demolition company, or a user who asks for it can go there.

## A matched set: cards, tiles, chapter art

When a film needs several pictures that must read as one set (a card per product, a tile per
chapter), make them in one run with one style. Give an image edit model two or three of the brand's
own pictures as references for material, colour and light, and one shared style sentence; each
prompt changes only the object. Ask for no text, no logos, no marks: the model draws the objects
and nothing branded, and the real logo and every word go on top in code. Generate square at the
model's high quality (about $0.21 an image at 1024 px with GPT Image 2.6 on fal), crop to the art
window, look at the set side by side, and redo the odd one out with the same sentence. Keep each
request and response beside its image, so anyone can see how it was made. Name a third party's
product (a coin, a card network) only as a generic object; their marks need their yes.

## Worlds: one master still, every variant an edit of it

1. Make one master still with a stand-in for the hero in place. A layout guide with a grey silhouette
   of the hero works: the model put the hero exactly where the grey shape was. A plain grey rectangle
   as a guide for a table was ignored; a silhouette of the hero was followed.
2. Remove the stand-in with an edit ("Remove the teapot completely. The table stays exactly where it
   is. Keep everything else in the image exactly the same, preserving the original style, lighting,
   composition, camera position and framing."). The result is the empty master.
3. Make every other variant as an edit of that same master, never of the previous variant. Name what
   must stay (the camera, the table's position, size and outline, the room's layout, the light source,
   the foreground corners), then the era or place to change. In testing, five eras made this way
   from one master came back with the hero's spot pixel-aligned. Chained edits drift and gather
   noise.
4. Check alignment on a crop with reference lines before building on them.

Some models' 9:16 is not exactly 9:16 (one returns 1536x2752). Cover-fit and crop every still yourself,
the same way for the plate and the hero layer.

## The hero: build it, never let a model draw it

- Blender from the brand's files (`blender.md`): extrude and bevel an SVG mark, or model the object;
  a material per variant (clay, bronze, cast iron, brushed steel, glass). Render a transparent layer at
  1.5x the film frame with an orthographic camera, so the hero lands at a known pixel position and the
  slow push never upscales.
- Metals need something to reflect. A dark card behind the camera with a soft warm blob on the
  light's side gives a highlight that falls off across a flat face; a faint dome on the face (a bump
  from x squared plus y squared) varies the reflection. Without it, flat metal reads as plastic.
- A key light close to the object (not far and big) gives the falloff that makes stone read as stone.
- Seat it: hide the base a few pixels behind the table's edge and add a soft contact shadow. A hero
  touching the edge exactly reads as floating.
- Glass with the brand mark inside: render the glass over the real plate (an emission plane behind
  it), not on transparency, or the tint and refraction are lost. Put an exact scaled copy of the
  official logo inside, as an emission when lit and dark when off.
- Bevels and rim tubes make the silhouette bigger than the outline (about 8 %) and move its centre.
  Measure the rendered alpha; don't trust the camera arithmetic. Fit the official file to the render
  and score it (IoU of the mark above 0.95), and keep the overlay picture in the film folder as proof.
- Every variant gets the same bevel and rim, or the silhouette jumps a few pixels at the cut.

## A timelapse from stills

A locked camera on one hero while the world changes around it (a city growing up around a library:
construction, a boom with neon and crowds, rain, snow, silence, then the hero lights up) reads with the
sound off, and stills make it cheaply: 15 generated frames cost about $3, against about $100 for the
same film as generated video, with no wobbling buildings. A real timelapse is a run of photos, so
stills switching on the beat look right. Stills carry the states; the one beat that is an action gets
a real clip (step 4).

1. A master still (the quiet start), then each state as an edit of the nearest earlier state. Here the
   states build on each other (towers before their neon), so chain them, unlike the eras above. Say
   "Nothing is damaged, broken or falling" when the brand's tone needs it.
2. Chained edits drift: each zoomed about 1.2 %, 4.6 % by the last frame. Line every still back up to
   the master with `align_stills.py` (each still matched to its parent, transforms chained), then crop
   about 5 % in the edit to hide the reflected edges:

   ```bash
   uv run --with opencv-python-headless --with numpy python $CORE/scripts/align_stills.py frames.json aligned/ --rows 0.42:0.85
   ```

3. Switch stills on the music's grid: quick dissolves (0.08 to 0.12 s) while the world builds, a hard
   cut on the drop, slower ones (0.15 to 0.4 s) as it quiets. A year counter sells the timelapse; key
   it to the states (the drop year on the drop), not to linear time, or the years drift off their
   pictures when the cut tightens.
4. The action beat (a gust blowing snow off the hero) is a first and last frame clip between its two
   neighbouring stills, never a still with drawn streaks. Keep it a whisper:
   - When the two frames differ a lot, a 4 s clip invents a big event to get there (a cloud erupting
     from behind the building reads as thrown snow). Ask for 8 s, describe fine powder in thin wisps
     off one edge and drifting flakes, put "cloud, plume, burst, thrown snow" in the negative prompt,
     and make two takes.
   - Line it up with `align_clip.py`: every frame matched to the stills on the hero, weak frames
     filled in and smoothed, colour matched to a blend of the two stills (a dusk sky can go pink, then
     teal):
     `uv run --with opencv-python-headless --with numpy python $CORE/scripts/align_clip.py clip.mp4 first.png last.png aligned_clip/ --rows 0.42:0.85`
   - Play it on a speed ramp (fast in, about 5x through the motion, fast out) and average the clip
     frames each film frame spans: it reads as a long exposure.
   - Even a natural take can be too much. Keep the motion at about 40 % over a plain blend of the
     clip's first and last frames: plate + 0.4 x (frame - plate).
   - Judge the motion at full speed. A frame sheet hides a thrown look.
5. Add what stills can't: rain and snow as particles, a light that flickers between a lit and an unlit
   edit of the same still, a slight exposure flicker, and one push-in at the end on the hero (the only
   camera move, so it lands as the payoff).
6. The official mark composited on a blank panel the model left, dimmed when the world covers it,
   flickering with the light, brightest at the end.
7. Keep it near 8 s. The same beats that ran 20 s, then 11.5 s, fit 8 s: quiet start 0.5 s, a still
   every half beat while the world builds, the drop by 1.75 s, the boom 1 s, each weather state 0.25
   to 0.5 s, the wind 0.75 s, the flicker 0.5 s, the push-in with the end line 1.75 s, the logo about
   1.3 s. Tighten every beat before cutting any, and re-cut the score you have (`recut.py`).

## Motion without a video model

A locked camera on a still world can carry 4 s a shot if the light lives:

- A slow push (about 4.5 % over a shot) centred on the hero; hero and table scale together.
- Flame shimmer: an SVG `feTurbulence` plus `feDisplacementMap` on the plate, masked to a soft
  ellipse around the flame only, a new seed every two frames.
- Flicker: brightness from two layers of noise (`@remotion/noise`), stronger on the plate than on the
  hero, plus a screen-blended radial glow at the light. Find each plate's light automatically
  (brightest 0.2 % of pixels in the upper part) instead of by eye.
- Dust motes drifting in the light, brighter near the source.
- A light sweep across the hero half a second before each cut, masked by the hero's alpha.
- A neon ignition for a reveal: on, on, off, off, off, on, off, off, on, on, off, on, then steady,
  frame by frame, plus a blurred screen copy for bloom.
- Into the end card: the lit mark stays exactly where it was, everything else cuts to black, then it
  scales into the official lockup.

## Motion with a video model

- Image-to-video prompts describe motion only; the frame already shows the subject, setting and light.
  One moment per clip.
- Write "The camera remains static." Negative prompts as a list of nouns ("music, voiceover,
  subtitles, text"), never "no ...". Audio in separate sentences ("SFX: ...", "Ambient noise: ...").
- Pin both ends with near-identical first and last frames when the camera must not move; mismatched
  scale between the two frames is what causes mid-clip morphing.
- An action that must end a certain way (a lid shut, a key turned): the end frame is an edit of the
  start (same camera, one change). Find the impact frame in the model's own foley with `onsets.py` and
  set the in-point so it lands on a bar line.
- Models still swing hinged doors wrongly (four of four takes on one model): hide the swing with a jump
  cut to the door landing.
- A logo on an object: generate it with a blank plate, composite the official file onto the start
  frame, lock the camera, then lay the official file over the shot in the edit, tracked by measuring the
  logo's brand colour per frame (models drift the mark within seconds and add a slow push even when told
  not to).
- Expect a keeper in 3 or 4 takes; rethink the shot after about 10.

## Sound for a reveal

- Give each variant its own material hit on the cut (stone thud, bronze ring, iron clang, a latch, a
  glass tone), placed by its measured onset (`sfxinfo.py`), not the file start.
- A hush before the drop: music models ignore a written hush (six of six takes ignored "sudden hush,
  near silence"). Make it in the mix: the score through a double lowpass (320 Hz) at -20 dB, a riser
  ending on the bar, then the score back at full level with a sub drop and the reveal on the same frame.
- Pick the take by measurement first (downbeat nearest 0, tempo nearest the ask), then by ear.

## Checks

Every cut two frames either side; the hero's bounds identical across variants; the mark against the
official file; captions at phone size; the first frame not black; -14 LUFS, true peak under -1.5 dBTP.

## When the budget runs out

Before using any other paid account, ask: a key on the machine is not permission to spend from it. fal
charges about the same as Google's own API for Veo 3.1 (about $0.40 a second) and Nano Banana Pro
(about $0.15 against $0.134 an image). With no video budget, use "Motion without a video model"; with
no image budget, a free local model (`tools.md`) or a typographic film.

## What the official guides say

Checked in late 2026; read the current guide before a big run.

- Nano Banana Pro: full sentences, subject plus action plus location plus composition plus style; name
  each reference image's job; say what you want instead of "no X". Weak on small text and complex
  lighting edits.
  https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-nano-banana ;
  https://blog.google/products/gemini/prompting-tips-nano-banana-pro/
- Veo 3.1: cinematography plus subject plus action plus context plus style; the GA
  `veo-3.1-generate-001` runs on Vertex (4, 6 or 8 s; 9:16; up to 4K).
  https://docs.cloud.google.com/vertex-ai/generative-ai/docs/video/video-gen-prompt-guide
- Review: Gemini as a second pair of eyes samples one frame a second by default; raise it for short
  clips and ask for timestamps. https://aistudio.google.com/docs/video-understanding
- Open tools worth knowing: SAM 2 (Apache-2.0) to measure a hero's drift from its mask; ffmpeg
  vidstab to remove leftover drift; Beat This! (MIT) for beats and bars (madmom's models are
  non-commercial); SeedVR2 (Apache-2.0) to upscale; color-matcher (GPL-3.0) to hold a tone
  steady across shots.
- Slop tells critics name: sweeping AI camera moves and too-perfect compositions, eras that flash by
  too fast to read, a careless grade, a hero that changes between shots.
