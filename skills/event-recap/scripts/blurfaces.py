#!/usr/bin/env python3
"""Hide faces on the working copies before the film is built: for people who asked not to be shown,
for children without a guardian's yes, and whenever you are unsure.

Faces are numbered as eyes.swift lists them for each photo in work/eyes.txt (1 = the first line for
that photo). Draw the numbers first, look, then hide:

  python3 blurfaces.py film/ --show 12 30            # work/faces/12.jpg, 30.jpg: every face boxed and numbered
  python3 blurfaces.py film/ 12:2 30:all             # face 2 of photo 12, every face in photo 30
  python3 blurfaces.py film/ 12:box=820,410,160,190  # a face eyes.swift missed (x,y,w,h in full-size pixels)
  python3 blurfaces.py film/ --undo 12               # put photo 12 back as it was

The face is pixelated to about 8 blocks across (then softened) inside an ellipse a little larger than
the face, which leaves hair and a turned head covered. The untouched photo is kept once as
work/orig/<id>.jpg. Cached plates for the photo (work/plates, written by photofilm.py) are deleted,
or the film would keep showing the old pixels.
Needs: python3, Pillow.
"""
import argparse
import glob
import os
import shutil
import sys

try:
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:
    sys.exit("Pillow is missing. Ask the user, then: python3 -m pip install Pillow")


def faces(work, pid):
    out = []
    path = os.path.join(work, "eyes.txt")
    if os.path.exists(path):
        for line in open(path):
            p = line.split()
            if len(p) >= 5 and p[0].split(".")[0] == str(pid):
                out.append(tuple(float(v) for v in p[1:5]))
    return out


def drop_plates(work, pid):
    plates = os.path.join(work, "plates")
    gone = 0
    for pat in (f"{pid}.png*", f"{pid}@*", f"room_{pid}.png*", f"crop_{pid}_*"):
        for f in glob.glob(os.path.join(plates, pat)):
            os.remove(f)
            gone += 1
    return gone


def hide(img, box, pad=0.3, blocks=8):
    x, y, w, h = box
    x0, y0 = int(x - w * pad), int(y - h * pad * 1.3)
    x1, y1 = int(x + w * (1 + pad)), int(y + h * (1 + pad * 0.8))
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, img.width), min(y1, img.height)
    if x1 - x0 < 4 or y1 - y0 < 4:
        return
    region = img.crop((x0, y0, x1, y1))
    bw = max(2, blocks)
    bh = max(2, round(blocks * (y1 - y0) / (x1 - x0)))
    px = region.resize((bw, bh), Image.Resampling.BILINEAR).resize(region.size, Image.Resampling.NEAREST)
    px = px.filter(ImageFilter.GaussianBlur(max(1, (x1 - x0) / bw / 4)))
    mask = Image.new("L", region.size, 0)
    ImageDraw.Draw(mask).ellipse([0, 0, region.width - 1, region.height - 1], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(max(1, region.width / 40)))
    img.paste(px, (x0, y0), mask)


def show(work, pid):
    src = os.path.join(work, "full", f"{pid}.jpg")
    img = Image.open(src).convert("RGB")
    d = ImageDraw.Draw(img)
    lw = max(3, img.width // 400)
    for n, (x, y, w, h) in enumerate(faces(work, pid), 1):
        d.rectangle([x, y, x + w, y + h], outline=(255, 225, 77), width=lw)
        d.rectangle([x, y - 12 * lw, x + 9 * lw * len(str(n)), y], fill=(0, 0, 0))
        try:
            d.text((x + lw, y - 11 * lw), str(n), fill=(255, 225, 77), font_size=10 * lw)
        except TypeError:  # Pillow before 10.1 has no font_size
            d.text((x + lw, y - 11 * lw), str(n), fill=(255, 225, 77))
    img.thumbnail((1600, 1600))
    os.makedirs(os.path.join(work, "faces"), exist_ok=True)
    out = os.path.join(work, "faces", f"{pid}.jpg")
    img.save(out, quality=88)
    print(f"{out}: {len(faces(work, pid))} faces numbered")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film", help="the film's folder (holds work/full and work/eyes.txt)")
    ap.add_argument("targets", nargs="*", help="id:n, id:all or id:box=x,y,w,h")
    ap.add_argument("--show", nargs="+", metavar="ID", help="draw numbered face boxes for these photos")
    ap.add_argument("--undo", nargs="+", metavar="ID", help="restore these photos from work/orig")
    a = ap.parse_args()
    work = os.path.join(a.film, "work")

    for pid in a.show or []:
        show(work, pid)
    for pid in a.undo or []:
        orig = os.path.join(work, "orig", f"{pid}.jpg")
        if not os.path.exists(orig):
            print(f"{pid}: nothing to undo")
            continue
        shutil.copy2(orig, os.path.join(work, "full", f"{pid}.jpg"))
        os.remove(orig)
        print(f"{pid}: restored, {drop_plates(work, pid)} cached plates deleted")

    todo = {}
    for t in a.targets:
        pid, _, what = t.partition(":")
        if not pid.isdigit() or not what:
            sys.exit(f"bad target {t!r}: use id:n, id:all or id:box=x,y,w,h")
        fs = faces(work, pid)
        if what == "all":
            boxes = fs
        elif what.startswith("box="):
            boxes = [tuple(float(v) for v in what[4:].split(","))]
        elif what.isdigit() and 1 <= int(what) <= len(fs):
            boxes = [fs[int(what) - 1]]
        else:
            sys.exit(f"{t}: photo {pid} has {len(fs)} faces in eyes.txt (run --show {pid} to see them)")
        todo.setdefault(pid, []).extend(boxes)

    for pid, boxes in todo.items():
        full = os.path.join(work, "full", f"{pid}.jpg")
        orig = os.path.join(work, "orig", f"{pid}.jpg")
        os.makedirs(os.path.dirname(orig), exist_ok=True)
        if not os.path.exists(orig):
            shutil.copy2(full, orig)
        img = Image.open(full).convert("RGB")
        for b in boxes:
            hide(img, b)
        img.save(full, quality=95, subsampling=0)
        print(f"{pid}: {len(boxes)} faces hidden, {drop_plates(work, pid)} cached plates deleted")


if __name__ == "__main__":
    main()
