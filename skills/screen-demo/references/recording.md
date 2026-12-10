# Recording a real run

Use this when the take is the proof: an agent doing a job, a CLI, a workflow. The run on screen is
real; only the editing makes it watchable.

Ask before recording anything. Say which window or which headless terminal, for how long, and what
will be on screen. Never record other windows, notifications or anything private (see
`references/privacy.md`).

## Contents

- Pick a way to record
- Recording an agent or CLI headless (VHS)
- A clean agent for the camera
- Measuring a take
- Recording one window (macOS)
- Typing for the user (macOS)
- A real web page without recording the screen
- Other systems

## Pick a way to record

| The run | Record it with | The user's screen |
| --- | --- | --- |
| An agent or CLI in a terminal | VHS, headless | Free: they keep working |
| A desktop app or anything with a GUI | One-window capture (macOS `screencapture`, OBS elsewhere) | The window must stay up |
| A public web page as a backdrop | A headless browser screenshot, video layered in | Free |

Default to VHS for anything that runs in a terminal. It needs no screen, no permissions and no
clean desktop, and every take starts from the same frame.

For a GUI demo where the zooms should follow the cursor by themselves, OpenScreen
(github.com/getopenscreen/openscreen, MIT, free, no watermark) records the screen and adds auto-zoom
on the cursor, cursor smoothing and click effects; its headless command line edits a `.openscreen`
file (zooms, notes, trims) and renders MP4 or GIF, and it ships an agent skill
(`npx skills add getopenscreen/openscreen --skill openscreen-demo`). Not tested here yet: ask before
installing, and judge its zooms against the hand-built ones in `editing.md`.

## Recording an agent or CLI headless (VHS)

VHS ([charmbracelet/vhs](https://github.com/charmbracelet/vhs), MIT) types into a real terminal
inside a hidden browser and writes the result to a video file. Install it only after the user
says yes: `brew install vhs ttyd` on macOS (VHS needs ttyd and ffmpeg; Homebrew pulls in ffmpeg
with VHS, not ttyd). Other systems are in its README.

1. Run `vhs assets/example.tape` once from a scratch folder. It lists a throwaway folder and prints
   the ffmpeg version: about 7.6 s at 2880x1620. If that works, the setup works.
2. Copy the tape for the real take and change only the part after `Show`.

What the example tape shows, and why:

- **2880x1620 with font size 45.** Twice the size of a 1080p film, so a camera zoom onto one line
  stays sharp.
- **A `Hide` block** for everything the viewer should not see: the folder, a neutral prompt
  (`PS1='$ '`, no user or machine name), an agent's launch and its first-run questions. `Show`
  starts the picture.
- **`Wait+Screen /regex/`** waits for text anywhere on screen. Plain `Wait` only reads the last
  line, which is usually the prompt again, so it times out.
- **`Set WaitTimeout`** above the longest step. For an agent run, a long `Sleep` (longer than the
  longest run you expect) is simpler than guessing its last line: the tail is trimmed later.
- **VHS writes 25 fps whatever `Set Framerate` says.** Measure times on the file, never from the
  tape (see Measuring a take).
- **Do not use VHS `Copy` and `Paste`.** They go through the system clipboard and overwrite the
  user's own clipboard while they work. Type the pasted part in the tape and cut its typing frames
  in the edit (`scripts/retime.sh`): it lands in one go and touches nothing.

## A clean agent for the camera

The screen should show the job and nothing else: no extra servers, plugins or custom commands in
the banner, the model the user really uses, the account they really use.

- **A throwaway folder outside the film's project,** deleted after. Inside the project, an agent
  asked to "save it for my edit" read "my edit" as the film itself and saved into the film's own
  `public/` folder.
- **Launch with the folder's own settings only.** For Claude Code:

  ```
  claude --setting-sources project --strict-mcp-config --disable-slash-commands \
    --model <the model the user uses> --permission-mode default \
    --allowedTools Bash Read Write Edit Glob Grep
  ```

  For other agents, the same idea: project config only, no extra tool servers, the user's model.
- **First-run questions go inside `Hide`.** A new folder opens Claude Code on a trust prompt with
  "No, exit" selected: press `Down`, then `Enter`. Other agents ask other things; run the launch
  once by hand to see them.
- **A two-line project note** in the folder (`CLAUDE.md`, `AGENTS.md` or whatever the agent reads):
  where files go and in what format. An invented example for an agent that downloads a clip and
  trims it:

  ```
  # demo-edit
  Video edit project. Clips go in footage/ as 1080p H.264 + AAC mp4 so any editor opens them (convert with ffmpeg if needed).
  ```

  Without a note, the agent changes its mind take to take: an AV1 file with a warning that the
  editor may not open it, a 360p file when told only "H.264", a line about an editor the user
  does not own. Never name a tool the user does not use in the note: the agent repeats it on screen.
- **Plan 3 to 6 takes.** Each is a full real run (and a full real cost). Keep the best one; never
  stitch two runs into one and call it one.

A take tape for an agent, after the same `Set` lines as the example:

```
Output tapes/take1.mp4
Set WaitTimeout 300s
Hide
Type `cd "$HOME/demo-edit" && clear && claude --setting-sources project --strict-mcp-config --disable-slash-commands --model <model> --permission-mode default --allowedTools Bash Read Write Edit Glob Grep`
Enter
Sleep 8s
Down
Enter
Sleep 4s
Show
Sleep 1.5s
Type "download this clip for my edit and keep the first 10 seconds https://example.com/clip"
Sleep 800ms
Enter
Sleep 140s
```

Look at the first frame after `Show` before anything else: an agent's banner can print the folder
path, the account or the plan. Fix the setup and record again rather than blurring a banner.

## Measuring a take

`scripts/retime.sh` needs seven times from the raw take. Find them on the file, resampled to
30 fps so they land on the film's frame grid.

1. Every frame where something changed (each typed character, Enter, new output):

   ```
   ffmpeg -hide_banner -i tapes/take1.mp4 \
     -vf "fps=30,scale=720:-1,select='gt(scene,0.0005)',showinfo" -f null - 2>&1 \
     | grep -o 'pts_time:[0-9.]*'
   ```

   Typing is a run of changes a character apart; the gaps are pauses. To keep only the bigger
   jumps (Enter, a block of output, the answer), raise the threshold step by step from `0.002`:
   how big a jump is depends on how much text appears at once.
2. Up close, to pick exact frames: `python3 ../video-core/scripts/filmsheet.py tapes/take1.mp4
   out/typing.jpg --from 1 --to 6 --fps 10`.

The times, all in seconds of the raw take:

| Name | The frame |
| --- | --- |
| TYPE0 | the first typed character. Not the `Show` frame: an empty input can show a grey suggestion first |
| PASTE0 | the first character of the pasted part (a link, a path) |
| PASTE1 | the frame the pasted part is complete |
| HOLD1 | the end of the hold before Enter (keep about 0.4 s) |
| ENTER0 | the Enter frame |
| RUN0 | the first output of the run |
| ANS | the first line of the answer |

## Recording one window (macOS)

Window capture leaves out notifications, the Dock and every other window.

```bash
# test the Screen Recording permission with a still first (the first run asks for it)
screencapture -x -t png check.png

# the id of the front Terminal window
osascript -e 'tell application "Terminal" to id of front window'

osascript -e 'set volume output muted true'      # nothing beeps into the take
caffeinate -dimsu -t 5400 &                        # keep the Mac awake through a long run
screencapture -x -o -v -l<WINDOW_ID> take1.mov &   # -l this window only, -o no shadow, -x no sound
# ... when the run is done, stop with SIGINT so the file is finalised
kill -INT <screencapture pid>
```

Tell the user before the permission prompt appears. Set the window up first: an opaque profile
(Terminal's "Pro" profile is see-through), a large font, about 1600x1000:

```applescript
tell application "Terminal"
  set p to settings set "Pro"
  set font size of p to 15
  set background color of p to {0, 0, 0, 65535}
  set t to do script "cd ~/demo-edit && clear"
  delay 1
  set current settings of t to p
  set bounds of front window to {80, 60, 1360, 808}
  return id of front window
end tell
```

## Typing for the user (macOS)

AppleScript `do script` pastes the text, but its newline does not submit inside an interactive
app. Bring the window forward, check it really is the front window, then press Return through
System Events. This needs the Accessibility permission for the terminal app.

```applescript
tell application "Terminal"
  do script "the prompt" in selected tab of window id <WINDOW_ID>
  set index of window id <WINDOW_ID> to 1
  activate
end tell
delay 0.5
tell application "Terminal" to set fid to id of front window
if fid is <WINDOW_ID> then tell application "System Events" to key code 36 -- Return
```

## A real web page without recording the screen

A headless Chrome loads a public page with no login and saves it as a picture. A Remotion project
already has one (`npx remotion browser ensure` downloads it); any Chrome or Chromium works:

```
"$CHROME" --headless --window-size=1560,832 --force-device-scale-factor=2 --screenshot=page.png <url>
```

In the film, the video plays inside the page's player as its own layer (measure the player's box
once on the screenshot), and the tab strip and address bar are drawn in code, so a cursor can
click the address bar and copy the link for real. It reads as the real site, and nothing from the
user's own browser (tabs, bookmarks, extensions, account picture) is in it.

## Other systems

- Linux, X11: `ffmpeg -f x11grab -video_size 1600x1000 -i :0.0+X,Y take1.mp4`. Wayland: OBS.
- Windows: OBS window capture, or `ffmpeg -f gdigrab -i title="<window title>" take1.mp4`.
- VHS works the same where it installs. For a window take, let the user type the prompt
  themselves.
