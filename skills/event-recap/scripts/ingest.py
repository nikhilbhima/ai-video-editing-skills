#!/usr/bin/env python3
"""Turn a folder of event photos into the numbered set an event recap is built from.

What it does, in order:
  1. Finds every photo (jpg, jpeg, png, heic, heif, tif) and every phone clip (mov, mp4, m4v) under the
     folder. A file named .jpg whose bytes 4 to 8 read "ftyp" is really HEIC and is treated as one.
  2. Reads each photo upright (its EXIF orientation applied), in sRGB, and when it was taken (EXIF
     DateTimeOriginal with sub-seconds, so a burst keeps its order; else the file's modified time,
     marked "mtime" in the list).
  3. Drops near-duplicates (chat exports and AirDrop leave copies under new names): a 16 x 16
     difference hash on the upright photo, keeping the largest of each match. Two photos whose EXIF
     times differ are never duplicates, so the frames of a burst all stay.
  4. Writes the rest in the order of the day as work/full/1.jpg, 2.jpg, ... (upright, full size,
     JPEG quality 95, no metadata, so no GPS). These ids are what ../video-core/scripts/photofilm.py
     and the film script use, so the script refuses to renumber an existing set without --force.
  5. Writes work/photos.csv (id, source file, taken, time source, size, seconds since the previous
     photo, duplicates dropped for it) and numbered contact sheets work/sheets/photos-01.jpg ...
  6. For each clip: one frame a second (at most 60), tiled into work/sheets/clip-<name>.jpg.

Usage:
  python3 ingest.py photos/ film/                     # writes film/work/full, sheets, photos.csv
  python3 ingest.py photos/ film/ --dupe-bits 10      # looser duplicate match (default 6 of 256 bits)
  python3 ingest.py photos/ film/ --per-sheet 30 --tile 300
  python3 ingest.py photos/ film/ --force             # renumber from scratch (only before the film script exists)

A long gap in the "gap_s" column usually means a new team on stage or a new part of the day.
Two cameras with clocks set differently will interleave wrongly: line them up on one shared moment.
Needs: python3 3.10+, Pillow; macOS `sips` (or the pillow-heif package) for HEIC; ffmpeg and ffprobe for clips.
"""
import argparse
import csv
import io
import math
import os
import shutil
import subprocess
import sys
from datetime import datetime

try:
    from PIL import Image, ImageCms, ImageDraw, ImageFont, ImageOps
except ImportError:
    sys.exit("Pillow is missing. Ask the user, then: python3 -m pip install Pillow")

try:
    import pillow_heif  # optional: lets Pillow open HEIC directly
    pillow_heif.register_heif_opener()
    HEIF_NATIVE = True
except ImportError:
    HEIF_NATIVE = False

PHOTO_EXT = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".tif", ".tiff"}
CLIP_EXT = {".mov", ".mp4", ".m4v"}


def is_heic(path):
    with open(path, "rb") as fh:
        head = fh.read(12)
    return head[4:8] == b"ftyp" and head[8:12] in (b"heic", b"heix", b"mif1", b"msf1", b"hevc", b"heim", b"heis")


def open_photo(path, tmp):
    """The photo upright and in sRGB, plus True if it had to go through sips."""
    via_sips = False
    if is_heic(path) and not HEIF_NATIVE:
        if not shutil.which("sips"):
            raise RuntimeError("HEIC needs macOS sips or the pillow-heif package")
        out = os.path.join(tmp, f"{abs(hash(path))}.jpg")
        if not os.path.exists(out):
            subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "best", path, "--out", out],
                           check=True, capture_output=True)
        path, via_sips = out, True
    img = Image.open(path)
    exif = img.getexif()
    img = ImageOps.exif_transpose(img)
    icc = img.info.get("icc_profile")
    if img.mode not in ("RGB", "L"):
        img = img.convert("RGB")
    if icc:
        try:
            src = ImageCms.ImageCmsProfile(io.BytesIO(icc))
            img = ImageCms.profileToProfile(img, src, ImageCms.createProfile("sRGB"), outputMode="RGB")
        except Exception:
            pass
    return img.convert("RGB"), exif, via_sips


def taken_at(exif, path):
    ifd = exif.get_ifd(0x8769) if exif else {}
    raw = ifd.get(36867) or (exif.get(306) if exif else None)
    if raw:
        try:
            t = datetime.strptime(str(raw).strip("\x00 "), "%Y:%m:%d %H:%M:%S").timestamp()
            sub = str(ifd.get(37521) or "").strip("\x00 ")
            if sub.isdigit():
                t += int(sub) / 10 ** len(sub)
            return t, "exif"
        except ValueError:
            pass
    return os.path.getmtime(path), "mtime"


def dhash(img):
    """16 x 16 difference hash: 256 bits, one per neighbouring pair of a 17 x 16 grey thumbnail."""
    g = img.convert("L").resize((17, 16), Image.Resampling.LANCZOS)
    px = list(g.getdata())
    bits = 0
    for r in range(16):
        row = px[r * 17:(r + 1) * 17]
        for c in range(16):
            bits = (bits << 1) | (row[c] > row[c + 1])
    return bits


def font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def contact_sheets(rows, full, sheets, per_sheet, tile, cols=6):
    f = font(max(12, tile // 16))
    pages = math.ceil(len(rows) / per_sheet)
    for p in range(pages):
        chunk = rows[p * per_sheet:(p + 1) * per_sheet]
        n_rows = math.ceil(len(chunk) / cols)
        sheet = Image.new("RGB", (cols * tile, n_rows * tile), "#1c1c1c")
        d = ImageDraw.Draw(sheet)
        for k, r in enumerate(chunk):
            im = Image.open(os.path.join(full, f"{r['id']}.jpg"))
            im.thumbnail((tile - 6, tile - 6), Image.Resampling.LANCZOS)
            x, y = (k % cols) * tile, (k // cols) * tile
            sheet.paste(im, (x + (tile - im.width) // 2, y + (tile - im.height) // 2))
            label = f"{r['id']}  {r['taken'][11:19]}"
            box = d.textbbox((x + 6, y + 6), label, font=f)
            d.rectangle([box[0] - 3, box[1] - 2, box[2] + 3, box[3] + 2], fill="#000000")
            d.text((x + 6, y + 6), label, fill="#ffe14d", font=f)
        out = os.path.join(sheets, f"photos-{p + 1:02d}.jpg")
        sheet.save(out, quality=85)
    return pages


def clip_sheet(path, sheets):
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        return "skipped (ffmpeg missing)"
    dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    try:
        dur = float(dur)
    except ValueError:
        return "skipped (no duration)"
    n = max(1, min(60, math.ceil(dur)))
    fps = n / dur
    rows = math.ceil(n / 6)
    name = os.path.splitext(os.path.basename(path))[0]
    out = os.path.join(sheets, f"clip-{name}.jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vf", f"fps={fps:.5f},scale=320:-2,tile=6x{rows}",
                    "-frames:v", "1", "-q:v", "4", out], check=False)
    return f"{dur:.1f} s, {n} frames -> {out}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", help="the folder of event files (searched with its subfolders)")
    ap.add_argument("film", help="the film's folder; work/ is created inside it")
    ap.add_argument("--dupe-bits", type=int, default=6, help="max differing hash bits (of 256) for a duplicate")
    ap.add_argument("--per-sheet", type=int, default=24)
    ap.add_argument("--tile", type=int, default=320, help="contact sheet tile size in px")
    ap.add_argument("--force", action="store_true", help="renumber even if work/full already has photos")
    a = ap.parse_args()

    work = os.path.join(a.film, "work")
    full, sheets, tmp = (os.path.join(work, d) for d in ("full", "sheets", "tmp"))
    if os.path.isdir(full) and any(n.endswith(".jpg") for n in os.listdir(full)) and not a.force:
        sys.exit(f"{full} already holds numbered photos. The film script refers to these ids; "
                 "rerun with --force only before it exists.")
    for d in (full, sheets, tmp):
        os.makedirs(d, exist_ok=True)
    if a.force:
        for n in os.listdir(full):
            if n.endswith(".jpg"):
                os.remove(os.path.join(full, n))

    photos, clips = [], []
    for root, _, names in os.walk(a.src):
        for n in sorted(names):
            p = os.path.join(root, n)
            ext = os.path.splitext(n)[1].lower()
            if n.startswith("."):
                continue
            if ext in CLIP_EXT:
                clips.append(p)
            elif ext in PHOTO_EXT:
                photos.append(p)

    items, failed, heic = [], [], 0
    for p in photos:
        try:
            img, exif, via_sips = open_photo(p, tmp)
        except Exception as e:
            failed.append((p, str(e)))
            continue
        heic += via_sips or is_heic(p)
        t, how = taken_at(exif, p)
        items.append({"src": p, "w": img.width, "h": img.height, "t": t, "how": how,
                      "hash": dhash(img), "bytes": os.path.getsize(p), "dupes": []})
        img.close()

    # keep the largest of each near-match (never two shots with different EXIF times: a burst);
    # the one kept inherits an EXIF time from a duplicate if it had none
    kept = []
    for it in sorted(items, key=lambda i: (i["w"] * i["h"], i["bytes"]), reverse=True):
        twin = next((k for k in kept if (k["hash"] ^ it["hash"]).bit_count() <= a.dupe_bits
                     and not (k["how"] == it["how"] == "exif" and abs(k["t"] - it["t"]) > 0.005)), None)
        if twin is None:
            kept.append(it)
            continue
        twin["dupes"].append(os.path.basename(it["src"]))
        if twin["how"] == "mtime" and it["how"] == "exif":
            twin["t"], twin["how"] = it["t"], "exif"

    kept.sort(key=lambda i: (i["t"], i["src"]))
    rows, prev = [], None
    for k, it in enumerate(kept, 1):
        img, _, _ = open_photo(it["src"], tmp)
        img.save(os.path.join(full, f"{k}.jpg"), quality=95, subsampling=0)
        img.close()
        rows.append({"id": k, "source": os.path.relpath(it["src"], a.src),
                     "taken": datetime.fromtimestamp(it["t"]).strftime("%Y-%m-%d %H:%M:%S.%f")[:23],
                     "time_from": it["how"], "width": it["w"], "height": it["h"],
                     "gap_s": "" if prev is None else f"{it['t'] - prev:.1f}",
                     "dupes_dropped": " ".join(it["dupes"])})
        prev = it["t"]
    shutil.rmtree(tmp, ignore_errors=True)

    with open(os.path.join(work, "photos.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) if rows else ["id"])
        w.writeheader()
        w.writerows(rows)
    pages = contact_sheets(rows, full, sheets, a.per_sheet, a.tile) if rows else 0

    print(f"{len(photos)} photo files, {heic} HEIC, {len(items) - len(kept)} near-duplicates dropped, "
          f"{len(kept)} photos -> {full}/1.jpg .. {len(kept)}.jpg")
    no_time = sum(1 for r in rows if r["time_from"] == "mtime")
    if no_time:
        print(f"LOOK {no_time} photos have no EXIF time and are placed by file time: check their order on the sheets")
    for p, e in failed:
        print(f"LOOK could not read {p}: {e}")
    print(f"{pages} contact sheets -> {sheets}/photos-NN.jpg; list -> {os.path.join(work, 'photos.csv')}")
    for c in clips:
        print(f"clip {os.path.basename(c)}: {clip_sheet(c, sheets)}")


if __name__ == "__main__":
    main()
