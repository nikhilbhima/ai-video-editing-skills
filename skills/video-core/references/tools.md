# Tools for each job

Every job lists the free option first. On a Mac, Apple's built-in frameworks come first: free,
local, no account. Prices and terms were checked in late 2026: confirm on the provider's pricing
page before quoting a cost. "Commercial" means the output may be used in a published film or ad
(`licenses.md`). Install commands are in `setup.md`; `CORE` is the video-core folder.

## Contents

- Picture engines
- Apple built-ins on a Mac
- Face tracking and centring
- Music
- Sound effects
- Voice
- Word timings
- Images and generated video
- Upscaling
- Looks and treatments
- Checks
- Parts, catalogs and style libraries
- Research and sourcing
- Cost of a typical film

## Picture engines

| Tool | Use it for | Cost | Notes |
|---|---|---|---|
| Python + ffmpeg (style scripts, `photofilm.py`) | Films from photos, clips and footage, no browser | Free, no Remotion licence | `engines.md` |
| Remotion 4 (default) | Motion graphics in React, rebuilt UI, word-timed text, true motion blur | Free for individuals and companies of up to 3 people; a company licence beyond that (about $25 a month per person who writes Remotion code) | macOS 15+, Linux glibc 2.35+, Windows x64 |
| HyperFrames | HTML + GSAP films; reuse a web app's real HTML and CSS | Free, Apache-2.0 | Node 22+, ffmpeg. Telemetry on by default |
| three.js (`@remotion/three`) | A small 3D world in one take: depth of field, motion blur, soft shadows | Free, MIT | About 0.6 s a frame at 1080p on an 8 GB M1 Air |
| Blender (EEVEE) | One photoreal hero object as still plates | Free, GPL; renders are yours | `blender.md`; the doctor prints the 3D tier |
| VHS (charmbracelet/vhs) | A terminal demo typed from a `.tape` script, identical every run | Free, MIT | For the screen-demo skill when the run is a CLI |
| ffmpeg | Every encode, cut, contact sheet, loudness read | Free | Burned-in styled captions need libass (`ffmpeg-full` on a Mac) |

## Apple built-ins on a Mac

Free, local, no account. Each needs the Xcode command line tools; run with `swift <file>` or build
once with `swiftc -O <file> -o <name>` for long runs.

| Script | Job | Needs | Notes |
|---|---|---|---|
| `cutout.swift` + `cutout.sh` | A person cut out of footage (Vision person segmentation) as transparent ProRes 4444 | macOS 12+ | About 0.2 s a frame on an M1. Off a Mac: rembg or MediaPipe selfie segmentation |
| `objcut.swift` | The main object of a still off its ground (Vision foreground mask), as an RGBA PNG | macOS 14+ | Check over mid-grey: a thin glass rim on black can come out partly missing |
| `faces.swift` | Face boxes per frame; `--lips` adds the lip opening (a speaker who has really finished) | macOS 12+ | Inner opening under about 0.01 is a closed mouth; talking runs 0.03 to 0.12 |
| `eyes.swift` | How open each eye is, to drop photos with closed eyes | macOS 12+ | About 0.3 or more open, under 0.15 closed |
| `isolate.swift` | Apple's Voice Isolation (the one Final Cut uses) offline: a hall's echo out of a talk | macOS 12+ | 85 % wet cut the echo after words by about 14 dB; at 100 % one word changed. Re-transcribe after, and trim its ~46 ms latency at 48 kHz |
| `upscale.swift` | Video super resolution, 4x (VideoToolbox) | macOS 26+, Apple Silicon | Apple's model downloads once: `upscale --check` says if it is ready; `upscale --download` fetches it, on the user's yes. Until then it exits with that message |
| macOS `say` | A scratch voice track while timing a cut | Built in | Personal, non-commercial licence: never in a published film |

`upscale.swift` reads raw frames and writes 4x frames:

```bash
swiftc -O $CORE/scripts/upscale.swift -o upscale
ffmpeg -i soft.mp4 -f rawvideo -pix_fmt rgb24 - | ./upscale 480 270 \
  | ffmpeg -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 30 -i - -c:v libx264 -crf 14 -pix_fmt yuv420p up.mp4
```

## Face tracking and centring

A 16:9 talk becomes a 9:16 clip by cropping, and the crop must hold the speaker like a locked-off
vertical camera, not chase the face. The talk-clips skill's `reframe.py` does this with
`../video-core/scripts/faces.swift`:

- One fixed crop per camera shot, from the median of the speaker's face boxes over that shot, with
  a little look room on the side they face. Never a crop that drifts with every head move.
- Say which face is the speaker when two are in frame (the guest's face can be the bigger one).
- Look shots up by frame number, never by rounded time: a cut time rounded to 1 ms hands a shot's
  first frame the previous shot's crop, a one-frame flash.
- Know the blow-up: a close-up cropped to full height is 1.78x and clean; a two-shot is about 2.8x
  and soft; one speaker from a wide at full frame is about 4.5x and smears. Stacked halves (speaker
  on top, the other person below) are about 2.2x and hold. Ask for each speaker's own recording
  before promising a full-frame vertical.
- To follow an action across the frame (a handshake), pan between two crop positions like an
  operator, the face in frame throughout.
- Off a Mac: detect faces with OpenCV (the DNN face detector, or `CascadeClassifier` for speed) or
  MediaPipe Face Detection, write the same `path x y w h` lines `faces.swift` prints, and feed those
  to the reframe. MediaPipe Face Mesh also gives the lip gap for checking lip sync.

## Music

| Tool | Cost | Commercial | Notes |
|---|---|---|---|
| A track the user owns, or picks from a free library (Pixabay Music, Mixkit) | Free | Yes for online use; Pixabay can draw Content ID claims | The user downloads it; never redistribute these files |
| CC0 music (Free Music Archive CC0 tag; Kimiko Ishizaka's Open Well-Tempered Clavier and Goldberg Variations) | Free | Yes | A real piano under a voice; its final chord can close the film |
| A score written as notes in numpy | Free | Yours | Last resort; every hit on the clock by construction; sounds plain (`sound.md`) |
| ElevenLabs Music, composition plans (`music.py`) | About $0.15 a minute | Paid plans, except film, TV, radio and games without Enterprise | Plans validated before sending (sections of 3 s or more). Ignores timestamps in a prompt; naming a real artist errors. 1 to 3 jobs at once |
| Google Lyria (Gemini API) | About $0.08 a song | Google claims no ownership; SynthID watermark | Returned the asked BPM in every measured take. Its copyright filter refuses some prompts at no charge |
| Google Lyria 3 Clip through [treg](https://treg.to) (`google-ai.music-gen.lyria-3-clip`) | About $0.04 for a 30 s take | As Lyria | Came back at 119.99 BPM when asked for 120. Stretch it with bar-line cuts (`sound.md`) |
| Stable Audio API | About $0.08 a generation | Yes, ads allowed | |
| Suno, Udio | n/a | n/a | No usable API or not commercial. Don't use |

Generate 2 to 4 takes, measure them, let the user pick by ear (`sound.md`).

## Sound effects

| Tool | Cost | Commercial | Notes |
|---|---|---|---|
| `scripts/sfxgen.py` | Free | Yours | 15 synthesized effects in about a second: key clicks, tick, pop, sub hit, impact, whooshes, whip, riser, reverse swell, shimmer, glitch, lock, sting |
| `assets/sounds/kenney/` | Free | CC0 | 25 recorded clicks, knocks and impacts to layer over the kit (its README says what each is for) |
| UI SFX (uisfx.com) | Free | Audio CC0, code MIT | 936 UI sounds in 12 packs; one pack per film |
| Openverse audio API (`license=cc0`) | Free, no key | Per file | About 100 calls a minute and 1,000 a day without a key, 20 results a page; keep each source page |
| Freesound, CC0 filter | Free | CC0 only | API token for previews; full files need OAuth or a manual download |
| earshot (github.com/Leonxlnx/earshot) | Free, local | MIT | `rank` picks the best of several files for a description; about 1.1 GB of models on first use; alpha |
| ElevenLabs Sound Effects (`eleven_text_to_sound_v2`) | Cents per effect | Paid plans | 0.5 to 30 s; prompt influence 0.5 to 0.6; about 12 at once |

## Voice

| Tool | Cost | Commercial | Notes |
|---|---|---|---|
| Breeze TTS 2 (`tts.py breeze`, mlx-community/Breeze-TTS-2-mlx-8bit) | Free, local, Apple silicon only | No: research and non-commercial | The best free voice: #16 for speech on Artificial Analysis (Elo 1230, December 2026) against Kokoro's 1059. Any voice described in words; English and Chinese. About 4.6 GB, 5 GB of memory; two short lines in 34 s including the model load on an M5 Air |
| Kokoro-82M (`tts.py kokoro`) | Free, local, any machine | Apache-2.0 (some non-English voices need credit) | About 330 MB; near real time on an M1 CPU |
| Chatterbox (resemble-ai/chatterbox) | Free, local | MIT code and weights | Inaudible watermark on every file; archived; clone only with the owner's consent |
| Mistral Voxtral TTS (`tts.py mistral`, `voxtral-mini-tts-3-0`) | About $0.013 per 1,000 characters | Output is the customer's | Preset voices in many languages; IPA phoneme hints for brand names; list presets with `tts.py mistral voices` and never use another user's clone |
| ElevenLabs TTS (`tts.py elevenlabs`) | About $0.08 per 1,000 characters (Turbo about half) | Paid plans; the free plan needs credit | Pronunciation dictionaries for names |
| Fish Audio (api.fish.audio/v1/tts) | Paid credits | Check the plan's terms | A second set of voices. POST the text with a voice reference id; the model is picked with a `model` request header (current names in its API docs). Not wired into `tts.py`: call it with curl and save WAV, then measure with `takes.py` |
| macOS `say`, Piper's common English voices | Free | No | Scratch tracks only |

## Word timings

| Tool | Cost | Notes |
|---|---|---|
| whisper.cpp (`words.py`, the default) | Free, local | Needs a ggml model; word starts moved to the real rise in loudness, usually within a frame |
| Mistral Voxtral (`words.py --engine mistral`) | Paid | Uses `voxtral-mini-2602`, the model that still gives word times (the newer Transcribe 3 gives segments only); it retires 2027-04-30 |
| ElevenLabs forced alignment (`words.py --engine elevenlabs --text ...`) | About $0.22 an audio hour | The most exact when the script is known, which it always is for TTS |
| ElevenLabs Scribe (`--engine elevenlabs`, no `--text`) | Same price | When there is no script |

Clipstral and other ways to search your own footage by words: `sources.md`.

## Images and generated video

Optional and paid. For atmosphere and worlds only, never for UI, text, logos, famous people or the
product itself (`generated-footage.md`).

- **Free, local:** on Apple Silicon with 16 GB or more, FLUX.2 klein or Z-Image Turbo through mflux
  (Apache-2.0). No free video model an agent can drive.
- **fal** holds most models on one prepaid balance and one key (`FAL_KEY`). Read the balance first
  (GET https://rest.alpha.fal.ai/billing/user_balance with the key), tell the user, and ask before any
  paid run with the cost. If a card fails at fal's checkout, try paying in your own currency.
- **treg** (treg.to) is a second one-key route to many providers' models, with prices shown before
  each call. Image edits on Gemini 3 Pro Image cost about $0.03 there; reference images need public
  URLs (`treg host <file>`).
- Images: Nano Banana (Gemini image) about $0.03 an image, Nano Banana Pro about $0.15 on fal
  ($0.134 on Google's own API); GPT Image; FLUX.
- Image to video: Kling 3.0 (about $0.11 to $0.17 a second at 1080p), Veo 3.1 (about $0.40 a second
  on fal; Lite on Vertex from about $0.08), Seedance. First and last frame clips pin both ends of an
  action (`generated-footage.md`).
- Change a clip you already have: Seedance 2.5 on Higgsfield (MCP) has an edit mode (re-prompt an
  existing clip: swap the background or the person, billed by the clip's length) and an extend mode,
  4 to 30 s, 480p to 4K, with a cheap 480p draft flag. A 5 s 720p vertical clip without sound was
  quoted at 35 credits (December 2026, quote only, nothing generated).
- Every video model redraws text each frame, so signage and logos garble: put text on top in the
  picture engine.

## Upscaling

Never upscale on your own: tell the user the clip is soft and ask, with the cost and the wait.

1. `upscale.swift` on a Mac with macOS 26+: free, local, 4x.
2. Real-ESRGAN (BSD-3-Clause; the ncnn-vulkan build runs on a Mac GPU): free, local, frames or stills.
3. Topaz Starlight on fal (Precise 2.5, 4x, about $0.08 a second): kept a face, glasses and lip
   movement natural where a plain zoom smeared. A 100 to 160 s clip took 50 to 80 minutes.

On faces, a full generative upscale reads as waxy "AI skin". Blend 40 % of the upscale with 60 % of
a plain Lanczos resize of the same frame (scale both to the output size, then
`blend=all_expr='A*0.4+B*0.6'`; check both have the same frame count), and let the user pick from a
full-frame grid (plain, 20, 30, 40, 65, 100 %). Upscale the edit at native size with no captions,
check lip sync still lines up, then add captions on top.

## Looks and treatments

- `scripts/dither.py`: two-colour dithered footage or stills (the halftone "edit" look); ordered
  Bayer for video, error diffusion for stills.
- `scripts/halftone.py`: a cut-out person as dots in brand colours, for footage too soft to show
  plainly.
- Dithering Studio (ditheringstudio.com, Apache-2.0): try 30 dither looks on a still in the browser.

## Checks

`filmsheet.py` (contact sheet, cuts, loudness), `motionqa.py` (still stretches, missing moves, loop
seams), `clipqc.py` (specs, freezes, black, odd frames, dead air), `mixcheck.py` (buried effects).
How to read them: `finish.md`.

## Parts, catalogs and style libraries

| Tool | Use it for | Licence |
|---|---|---|
| HyperFrames catalog (`npx hyperframes add <name>`) | About 450 blocks: `grid-pixelate-wipe`, `vfx-shatter`, `world-map`, captions | Apache-2.0 |
| The product-film skill's `parts/` | A clicking pointer, agent steps, a streamed answer, a terminal, charts, a whip pan | MIT / Apache-2.0, headers kept |
| mg-styles-15 (Vincentwei1021/mg-styles-15) | 15 motion styles with prompts, source and a review rubric | MIT |
| Video Shotcraft (Vincentwei1021/video-shotcraft) | 150 Remotion promo shots to port | Apache-2.0 code; never its audio |
| anidoodle (alexgreensh/anidoodle) | 32 drawn styles where the picture draws itself | Apache-2.0 |
| papercraft (xikhar/papercraft) | Pop-up paper scenes with a tilt-shift look | MIT |
| ibelick/skills | Filming a site on a screen, device frames, `extract-taste` | MIT |
| motion2code (lovisdotio/motion2code) | Rebuild a reference motion as SVG + GSAP | MIT |
| greensock/gsap-skills | Kinetic type and UI motion in HTML films | MIT |
| Simple Icons | Other apps' glyphs for "works with" shots; pin a version | CC0 (marks stay their owners') |
| Lottie (`@remotion/lottie`) | A designer's After Effects animation the maker supplies | MIT |
| Excalidraw | A hand-drawn storyboard for the plan | MIT |
| Supercut (0xpratzyy/supercut) | Match cuts our match-cut skill doesn't make: one face eye-locked across years, a word on real signs or headlines, tracked circles in moving clips, motion match cuts; exports a Premiere/Resolve timeline | MIT |
| Subtle (0xpratzyy/subtle) | Local animated captions in 26 styles and beat-synced lyric videos | MIT |
| promo-teaser (designeraashish/skills) | A five-act teaser from clips and a few words, with a cue sheet for sound (`finish.md`) and a dot-matrix counter | MIT |
| huashu-motion (alchaincyf/huashu-motion) | Launch films with a review page where you click a frame to leave a note, and a score written as notes | MIT |
| make-the-film (JamesDimachkie/make-the-film) | A 57-line skill: the agent writes its own renderer and score on one clock; its tests are in `directing.md` | Apache-2.0 |
| Brag (latent-spaces/brag) | A one-command launch video of a project you just built, on HyperFrames | MIT |
| claude-animated-shorts (mromidev) | Vertical story shorts in a three.js world, sound made in code, a ducked mix | MIT |
| ffmpeg-skill (kajisho5/ffmpeg-skill) | 41 local FFmpeg edits (cut, captions, reframe, loudness) with a review page | MIT |

Each is another person's whole method: read it for ideas and timings, run it when its job is
exactly the ask, and keep our plan, checks and sound. Naomi Metzger's cookbook
(naomimetzger/cookbook, talking-head recipes) has its own licence: free on your own videos, never
copied into another tool, so learn from it and write your own code. OpenMontage is AGPL: ideas only.

Remotion extras (same exact version as `remotion`): `@remotion/motion-blur`, `@remotion/noise`,
`@remotion/layout-utils`, `@remotion/transitions` (only `slide`, `wipe`, `iris`, `fade`,
`clockWipe`, `flip`), `@remotion/media-utils`, `@remotion/rough-notation`, `@remotion/sfx` (only
the CC0 sounds, `licenses.md`).

## Research and sourcing

- `study.py` (a reference film's cuts, loudness and contact sheet), `xpost.py` (X posts, no login),
  `museum.py` (CC0 and public-domain pictures): `research.md`.
- `sources.md`: footage, image, music and sound-effect sources with their licences, Clipstral and
  the archive APIs.
- rea-video (Apache-2.0): a shot-by-shot breakdown of a reference. dissect (0xpratzyy/dissect, MIT)
  does the same as a Claude Code skill.
- Footage helpers, all free and local: PySceneDetect (BSD-3-Clause) splits long footage at its shot
  changes; auto-editor (Unlicense) cuts silence and exports an editor's timeline; WhisperX
  (BSD-2-Clause) word timings; DeepFilterNet (MIT or Apache-2.0) cleans noise off a voice; RIFE
  (MIT) makes in-between frames for slow motion. Not for paid films: ProPainter and CodeFormer
  (non-commercial licence), Ultralytics YOLO (AGPL).
- [Monid](https://app.monid.ai): data APIs on one key, for what plain fetching cannot reach.
  Reddit, TikTok and YouTube are free (search, posts, comments, channel videos, YouTube
  transcripts; a shared daily limit): use them to see what works in a niche (`research.md`).
  Paid per call: SEO numbers (DataForSEO, Ahrefs) for an explainer's real figures.
- A headless browser (Playwright, or the agent's own) for screenshots of the product's site.
- Idea galleries, never copied: prompt-motion.com and the Awesome Opus 5.5 Videos list.

## Cost of a typical film

- Free path: $0 (a library track the user picks, Breeze or Kokoro voice, whisper.cpp timings, synthesized and
  CC0 effects, Apple tools on a Mac).
- Typical paid path: 4 music takes, 15 effects and a few voice lines come to well under $2 in API
  usage.
- Time: a first cut takes 1 to 3 hours of agent time; each later cut 10 to 30 minutes. Renders take
  minutes; Blender frame sequences take hours.
