# Keeping private data off screen

A screen demo shows a real machine, so it can show real private things: an email in an agent's
output, a key in an error, a user name in a prompt. Keep them out of the take first; find and
blur what still gets in; check the delivered file again.

## Contents

- Before the take
- Find it in the recording
- Blur it
- Stand-ins over blur
- Keep the raw take private

## Before the take

- **Record one window or a headless terminal,** never the whole screen (`references/recording.md`).
- **A neutral prompt.** Most prompts print the user name and the machine name. Set `PS1='$ '` (bash)
  or `PROMPT='%% '` (zsh) inside the tape's `Hide` block.
- **A throwaway folder with a neutral name,** so paths on screen say nothing about the user.
  `ls -l` prints the owner's login name: use plain `ls` on camera.
- **Check the agent's banner.** Some agents print the folder path, the account, the organisation or
  the plan on launch. Look at the first frame after `Show` on a test take.
- **Mute the machine and turn notifications off** for a window take (macOS:
  `osascript -e 'set volume output muted true'` and a Focus mode). Window capture already leaves
  notifications out; the sound would still get in.
- **Stand-in data where you can.** If the job does not need the user's real files, give it invented
  ones (an empty `footage/` folder, a sample CSV).
- **A public web page through a headless screenshot,** not the user's own browser: no tabs,
  bookmarks, extensions or account picture (`references/recording.md`).
- **Never put a key on screen.** Keys live in the environment or the system keychain, set before
  `Show`. If an error prints one anyway, the take is out: rotate the key and record again.

## Find it in the recording

Private values in a take are mostly in the output: emails, names, domains, order numbers. Find
them three ways, because each one misses some:

1. **An email pattern** over the text OCR reads.
2. **Any line with "@"**, because OCR misreads parts of an address (it has read "@" as "c").
3. **Every value you know the run produced.** Pull them from the run's own output files (each
   domain, name and address) into `known.txt`, one per line, and match them in the OCR text.

Sample the frames (every frame for a short run; the timelapse stills for a long one), OCR them with
macOS Vision, and mark the lines to blur:

```swift
// ocr.swift: every line of text macOS Vision finds in each PNG, with its box in pixels.
// Build: swiftc ocr.swift -o ocr    Run: ./ocr frames/*.png > text.tsv
import AppKit
import Foundation
import Vision

for path in CommandLine.arguments.dropFirst() {
  guard let img = NSImage(contentsOfFile: path),
        let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
  let req = VNRecognizeTextRequest()
  req.recognitionLevel = .accurate
  req.usesLanguageCorrection = false
  try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
  let W = Double(cg.width), H = Double(cg.height)
  for obs in req.results ?? [] {
    guard let top = obs.topCandidates(1).first else { continue }
    let b = obs.boundingBox
    print("\(path)\t\(Int(b.minX * W)),\(Int((1 - b.maxY) * H)),\(Int(b.width * W)),\(Int(b.height * H))\t\(top.string)")
  }
}
```

```python
# mark.py: pick the OCR lines to blur. Usage: python3 -I mark.py text.tsv known.txt > blur.tsv
import re
import sys

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
known = [k.strip().lower() for k in open(sys.argv[2]) if k.strip()]
for line in open(sys.argv[1]):
    path, box, text = line.rstrip("\n").split("\t", 2)
    low = text.lower()
    why = "email" if EMAIL.search(text) else "@" if "@" in text else next((k for k in known if k in low), "")
    if why:
        print(f"{path}\t{box}\t{why}\t{text}")
```

On Linux or Windows, use Tesseract (`tesseract frame.png - tsv`) for the OCR step, turn its word
boxes into the same `path<TAB>x,y,w,h<TAB>text` lines, and keep the same three matches.

## Blur it

Blur the whole line, not just the part OCR matched: the box OCR gives for part of a line can be off
by a character or two.

```python
# blur.py: pixelate, then blur, every box in blur.tsv, in place. Usage: python3 -I blur.py blur.tsv
import sys

from PIL import Image, ImageFilter

for line in open(sys.argv[1]):
    path, box = line.split("\t")[:2]
    x, y, w, h = map(int, box.split(","))
    im = Image.open(path).convert("RGB")
    area = (max(0, x - 14), max(0, y - 8), min(im.width, x + w + 14), min(im.height, y + h + 8))
    part = im.crop(area)
    small = part.resize((max(1, part.width // 14), max(1, part.height // 14)), Image.BILINEAR)
    im.paste(small.resize(part.size, Image.BILINEAR).filter(ImageFilter.GaussianBlur(10)), area)
    im.save(path)
```

Pixelating to 1/14 size first, then blurring, removes far more than a light blur does. For a
key, a password or anything that could hurt someone, use a solid box or drop the frame. For a
moving terminal, blur the frames, then rebuild the clip from them (`references/editing.md`, A long run as a
timelapse, has the two ffmpeg lines).

Then check until it is clean:

1. Run the OCR again on the blurred frames, and again on frames pulled from the delivered file.
   Repeat until all three matches find nothing.
2. Look by eye on a contact sheet: `python3 ../video-core/scripts/filmsheet.py out/film.mp4
   out/privacy.jpg --fps 2`. OCR misses small, fast or partly covered text.

## Stand-ins over blur

On cards you draw yourself (a results card, a list), never draw a private value at all:

- Emails: the first letter, then a mask (`a•••@•••`), or random letters of the same length,
  blurred.
- Names and companies: invented stand-ins, or the first letter only.
- Numbers that identify someone (orders, accounts): drop them; keep only the totals.

A stand-in reads cleaner than a blurred real value, and there is nothing to un-blur.

## Keep the raw take private

- The unblurred raw take never goes into anything shared: not a preview, not a draft link, not the
  film's repo. Add the tapes folder to `.gitignore` and say so in the project's README.
- Delete the throwaway recording folder when the film is done, after asking the user.
