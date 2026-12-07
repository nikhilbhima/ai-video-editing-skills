# example.tape: a harmless VHS recording to check the setup before a real take.
# It lists a throwaway folder and prints the ffmpeg version, nothing else.
#
#   vhs assets/example.tape          writes example.mp4 in the current folder
#
# Copy it for a real take: keep the Hide block for everything the viewer should not see
# (the folder, the prompt, an agent's launch and its first-run questions), then Show.
# VHS writes 25 fps whatever Framerate says: measure times on the file (references/recording.md).

Output example.mp4

Require ffmpeg

Set Shell "bash"
Set FontSize 45
Set Width 2880
Set Height 1620
Set Padding 54
Set Framerate 30
Set TypingSpeed 45ms
Set WaitTimeout 60s
Set Theme { "name": "demo-dark", "black": "#1a1a1a", "red": "#ff6b6b", "green": "#8bd49c", "yellow": "#f0c674", "blue": "#7aa6da", "magenta": "#c397d8", "cyan": "#70c0b1", "white": "#e8e6e3", "brightBlack": "#6b6b6b", "brightRed": "#ff8787", "brightGreen": "#a8e6b5", "brightYellow": "#ffd88a", "brightBlue": "#9ec1ef", "brightMagenta": "#d7b4e6", "brightCyan": "#93d8cc", "brightWhite": "#ffffff", "background": "#141414", "foreground": "#e8e6e3", "cursor": "#e8e6e3", "selection": "#333333" }

# Off camera: a neutral prompt (no user or machine name), a throwaway folder with two
# stand-in files, a clean screen.
Hide
Type `export PS1='$ ' && cd "$(mktemp -d)" && touch notes.txt clip.mp4 && clear`
Enter
Sleep 1s
Show

Sleep 1s
Type "ls"
Sleep 600ms
Enter
Sleep 1.5s

Type "ffmpeg -version | head -1"
Sleep 600ms
Enter
Wait+Screen /Copyright/
Sleep 3s
