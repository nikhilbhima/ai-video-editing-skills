# Setup: installs, keys, the film folder

Install only what the approved plan lists. Before each install, say what it is, why it is needed,
the command, and the rough download size. Prefer installs local to the film folder (npm packages, a
Python venv) over global ones. Re-run `node $CORE/scripts/doctor.mjs` after installing.

## installs.json

Record each install or download in `installs.json` in the film folder, so the clean-up at the end
knows exactly what this film added:

```json
[
  {"what": "Remotion packages", "where": "node_modules/", "size": "420 MB",
   "remove": "rm -rf node_modules", "shared": false},
  {"what": "whisper base.en model", "where": "~/.cache/whisper/ggml-base.en.bin", "size": "142 MB",
   "remove": "rm ~/.cache/whisper/ggml-base.en.bin", "shared": true},
  {"what": "ffmpeg", "where": "Homebrew", "size": "90 MB", "remove": "brew uninstall ffmpeg",
   "shared": true}
]
```

`shared: true` marks things other films or apps can use (ffmpeg, Node, Blender, models in a cache
folder). Suggest keeping those if they plan more films; suggest deleting film-only bulk
(node_modules, venvs, renders of old cuts). Never remove something that was on the machine before
this film. `tts.py kokoro` may copy espeak's data (about 19 MB) to the temp folder as
`kokoro-espeak-ng-data` when the venv path is long; record it if it appears.

## What each job needs

- Every film: Node 22+, Python 3.10+ with numpy, ffmpeg and ffprobe, git.
- Contact sheets: Pillow.
- Styled captions burned in by ffmpeg (the `subtitles` and `ass` filters): an ffmpeg built with
  libass. On a Mac that is Homebrew's `ffmpeg-full` (keg-only, so put it first on PATH for the
  session); plain `ffmpeg` everywhere else usually has it. The doctor says whether yours does.
- OpenCV tools (`align_stills.py`, `align_clip.py`, some style scripts) and clean Python
  environments: uv. `uv run --with opencv-python-headless --with numpy python <script>` builds a
  throwaway environment, so OpenCV never touches the system Python.
- Remotion: installed per film by `npm install` (about 450 MB of packages). Its headless Chrome
  (about 190 MB) downloads on the first render into `node_modules/.remotion`, and renders add a
  webpack cache in `node_modules/.cache` (about 170 MB): node_modules grows to about 650 MB.
  Deleting node_modules removes all of it. Optional: `npx skills add remotion-dev/skills` adds
  Remotion's own API skills.
- HyperFrames: Node 22+ and ffmpeg; `npx hyperframes init`. Its telemetry is on by default; offer
  `npx hyperframes telemetry disable`.
- Blender: only for 3D plates, and only if the doctor's 3D tier allows it (`blender.md`).
- A scripted terminal demo: VHS (charmbracelet/vhs, MIT) records a `.tape` script of typed
  commands to video, the same every run.
- Reference films: yt-dlp.
- Free voice: Breeze TTS 2 through mlx-audio on an Apple silicon Mac (about 0.5 GB plus a 4.6 GB
  model; research and non-commercial licence); Kokoro anywhere else (kokoro-onnx, about 330 MB).
- Free word timings: whisper.cpp plus one model (base.en is about 150 MB).
- The Apple tools (`cutout.swift`, `objcut.swift`, `faces.swift`, `eyes.swift`, `isolate.swift`,
  `upscale.swift`): macOS with the Xcode command line tools (`xcode-select --install`). Video super
  resolution needs macOS 26 or later on Apple Silicon and a one-time download of Apple's model
  (`tools.md`, Apple built-ins).

## Install commands

macOS (Homebrew; on an Intel Mac ffmpeg compiles from source and takes a while):

```
brew install node ffmpeg yt-dlp whisper-cpp uv vhs
brew install ffmpeg-full             # only for burned-in styled captions (libass); keg-only:
export PATH="$(brew --prefix ffmpeg-full)/bin:$PATH"   # run in the film's shell, not in a profile
brew install --cask blender          # Apple Silicon gets the current Blender; Intel Macs get 4.5 LTS
xcode-select --install               # the Apple tools
python3 -m pip install --user numpy pillow
```

Windows (winget):

```
winget install OpenJS.NodeJS.LTS Gyan.FFmpeg yt-dlp.yt-dlp Python.Python.3.12 Git.Git astral-sh.uv charmbracelet.vhs
winget install BlenderFoundation.Blender
py -m pip install numpy pillow
```

Linux (Debian or Ubuntu):

```
sudo apt install ffmpeg python3-numpy python3-pil git
curl -LsSf https://astral.sh/uv/install.sh | sh
# Node 22: use nodesource or nvm; yt-dlp: pipx install yt-dlp; Blender: snap install blender --classic
# VHS: see github.com/charmbracelet/vhs; whisper.cpp: build from github.com/ggml-org/whisper.cpp
```

The engines install per film, inside the film folder, so nothing global changes:

```
npx create-video@latest              # a new Remotion project (or copy a style skill's starter, then npm install)
npx hyperframes init my-film         # a new HyperFrames project; Node 22+ and ffmpeg
```

Keep every `remotion` and `@remotion/*` package on the same exact version, and pin HyperFrames
(`npx hyperframes@<version>`) once a film starts, so later cuts render the same.

Heavy or conflicting Python packages go in a venv inside the film folder:

```
python3 -m venv .venv && .venv/bin/pip install numpy pillow kokoro-onnx soundfile
```

Whisper model for whisper.cpp (ask first, about 150 MB):

```
mkdir -p ~/.cache/whisper && curl -L -o ~/.cache/whisper/ggml-base.en.bin \
  https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.en.bin
```

Breeze (ask first, Apple silicon only, about 5 GB in all): `uv tool install --python 3.12 mlx-audio`.
The model `mlx-community/Breeze-TTS-2-mlx-8bit` downloads into `~/.cache/huggingface/hub` on the
first `tts.py breeze` run; record both in the installs list (remove with `uv tool uninstall
mlx-audio` and by deleting the model's folder in that cache).

Kokoro (ask first, about 330 MB): `pip install kokoro-onnx soundfile` in the film's venv, then
download `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the kokoro-onnx GitHub releases into
`~/.cache/kokoro` (or any folder passed to `tts.py --model-dir`). The doctor reports whether the
whisper model, mlx-audio, the Breeze model and the Kokoro files are found.

## API keys

- The scripts read keys from environment variables only: `ELEVENLABS_API_KEY`, `MISTRAL_API_KEY`,
  `GEMINI_API_KEY`, `FAL_KEY`, `OPENAI_API_KEY`. The doctor reports which are set, never the value.
- Ask the user to set a key themselves; never ask them to paste it into the chat, and never print
  it. Easiest: a `.env` file in the film folder, listed in `.gitignore`, loaded with
  `set -a; . ./.env; set +a` (macOS or Linux) before running a script.
- macOS users who prefer the Keychain:
  `security add-generic-password -a "$USER" -s ELEVENLABS_API_KEY -w` (prompts for the value), then
  `export ELEVENLABS_API_KEY=$(security find-generic-password -a "$USER" -s ELEVENLABS_API_KEY -w)`.
- MCP connectors sign in through the browser instead of a key. If the user already has one
  connected in their agent, use it and say so in the plan.
- A free ElevenLabs plan is non-commercial and needs credit in the title: say so before using it.

## The film folder

One folder per film, outside any product repo, with its own git:

```
my-film/
  DIRECTION.md            beats, times, sound, the source of every fact
  installs.json           what this film installed or downloaded, and how to remove it
  src/                    the picture (from the style skill's starter, if it has one)
  src/data/timeline.json  every time and every audio event; the picture and mix.py both read it
  audio/music/            takes and the re-cut score
  audio/sfx/              effects
  audio/voice/            voice takes and their .words.json
  public/                 what the engine serves (the final audio, images, plates, SOURCES.md)
  refs/                   reference films and studies (gitignored)
  out/                    renders, stills, contact sheets, deliverables (gitignored)
```

Commit each cut ("cut 3: tighter intro, slice back") so any earlier cut can be rebuilt.

## Small machines (8 GB RAM)

- Remotion: `--concurrency=2` to `4`. Close the browser while rendering. The doctor suggests a
  concurrency for this machine.
- Never run Blender and a render at the same time, or two renders at once.
- Blender: EEVEE stills at 4K take about 30 to 50 s each on an M1. Frame sequences take hours.
- Clean up after: Remotion leaves `remotion-webpack-bundle-*` folders (about 35 MB each) in the temp
  folder after stills runs.

## Sandboxes

Remotion and HyperFrames render through headless Chrome. Some agent sandboxes (Codex on macOS, for
one) block Chrome from starting. If a render fails with a browser launch error inside a sandbox, give
the user the exact render command to run in their own terminal.
