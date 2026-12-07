#!/usr/bin/env python3
"""Public-domain picture search for a match cut (or any film made of found images).

Searches four open collections that say, object by object, that a picture is free to use, and keeps only
those: the Cleveland Museum of Art (CC0), the Met (isPublicDomain), NASA (US government work, third-party
credits skipped) and Wikimedia Commons (CC0 / public domain / PD-*, no attribution required). Every
candidate keeps its licence, its date and its page, so the credits and a year counter come straight from
the record. Only metadata and image bytes are fetched; nothing downloaded is ever run.
For footage, music, sound effects and more collections, see video-core's references/sources.md.

Notes on the sources:
  - Cleveland is the best source for objects: a CC0 flag, a creation date and a 3400 px print per object.
    Its photos of medals and other two-sided objects often show the front and the back side by side,
    so one photo can give two shapes (match-cut's shapelock.py --split L / R).
  - The Met's object API is rate limited: this pauses between object calls.
  - Wikimedia asks scripts to use its standard thumbnail sizes, so a full-size fetch takes the 3840 px
    thumbnail (or the original when it is smaller).
  - The Art Institute of Chicago blocks scripted access, so it is not a source here.

Usage:
  python3 museum.py search "wooden wheel" "pocket watch" --sources cma,met,nasa,wiki --limit 60 --out sources/
      appends unique candidates to sources/candidates.jsonl and saves a preview of each to
      sources/thumbs/<id>.jpg; prints counts per source
  python3 museum.py fetch sources/ cma_144552 wiki_Some_file_123 [--all]
      downloads full-size originals to sources/<source>/<id>.<ext> (skips files already there)
  python3 museum.py sheet sources/ out.jpg [--query "wooden wheel"] [--cols 8]
      a labelled contact sheet of the previews, to pick by eye

candidates.jsonl fields: id, source, institution, query, title, date, page_url, thumb_url, image_url,
alt_url, width, height, licence, credit.

Needs: python3 (Pillow only for `sheet`).
"""
import argparse
import html
import json
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

UA = "ai-video-editing-skills-museum/1.0"
FIELDS = ["id", "source", "institution", "query", "title", "date", "page_url", "thumb_url", "image_url",
          "alt_url", "width", "height", "licence", "credit"]
FOLDER = {"cma": "cma", "met": "met", "nasa": "nasa", "wiki": "wikimedia"}


# ---------- HTTPS with a fallback CA bundle (python.org builds ship without one)

def urlopen(req, timeout=180):
    try:
        return urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.HTTPError:
        raise
    except urllib.error.URLError as e:
        if "CERTIFICATE_VERIFY_FAILED" not in str(e.reason):
            raise
    ctx = None
    try:
        import certifi  # type: ignore
        ctx = ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        if os.path.exists("/etc/ssl/cert.pem"):
            ctx = ssl.create_default_context(cafile="/etc/ssl/cert.pem")
    if ctx is None:
        sys.exit("HTTPS certificate check failed. On a python.org install run 'Install Certificates.command' "
                 "in the Python folder, or `pip install certifi`.")
    return urllib.request.urlopen(req, timeout=timeout, context=ctx)


def get(url, timeout=60, raw=False, tries=3):
    url = url.replace(" ", "%20")                   # some NASA ids have spaces in their file URLs
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(tries):
        try:
            with urlopen(req, timeout=timeout) as r:
                data = r.read()
            return data if raw else json.loads(data)
        except Exception as e:  # noqa: BLE001  (network errors of every kind: retry, then report)
            if attempt == tries - 1:
                print(f"  failed: {url[:110]} ({e})", file=sys.stderr)
                return None
            time.sleep(2 * (attempt + 1))


def strip_html(s):
    return html.unescape(re.sub(r"<[^>]+>", " ", s or "")).strip()


def safe_id(i):
    """Ids come from outside APIs and name files on disk: letters, digits, _ . - only, never '..'."""
    s = re.sub(r"[^A-Za-z0-9_.-]+", "_", str(i)).strip("._")[:120]
    return s.replace("..", "_") or "item"


def row(**kw):
    out = {k: "" for k in FIELDS}
    out.update(width=0, height=0)
    out.update(kw)
    out["id"] = safe_id(out["id"])
    return out


# ---------- the sources

def cma(q, n):
    u = "https://openaccess-api.clevelandart.org/api/artworks/?" + urllib.parse.urlencode(
        {"q": q, "cc0": 1, "has_image": 1, "limit": n})
    d = get(u) or {}
    out = []
    for a in d.get("data", []):
        im = a.get("images") or {}
        if a.get("share_license_status") != "CC0" or not im.get("web"):
            continue
        big = im.get("print") or im["web"]
        out.append(row(id=f"cma_{a['id']}", source="cma", institution="Cleveland Museum of Art", query=q,
                       title=a.get("title", ""), date=a.get("creation_date") or "", page_url=a.get("url", ""),
                       thumb_url=im["web"]["url"], image_url=big["url"],
                       width=int(big.get("width") or 0), height=int(big.get("height") or 0), licence="CC0"))
    return out


def met(q, n):
    u = "https://collectionapi.metmuseum.org/public/collection/v1.1/search?" + urllib.parse.urlencode(
        {"q": q, "hasImages": "true", "limit": n * 2})   # v1/search answers 410 Gone since late 2026
    d = get(u) or {}
    out = []
    for i in (d.get("objectIDs") or [])[: n * 2]:   # some come back without a public-domain image
        if len(out) >= n:
            break
        time.sleep(0.3)                             # the object API is rate limited
        o = get(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{i}")
        if not o or not o.get("isPublicDomain") or not o.get("primaryImage"):
            continue
        out.append(row(id=f"met_{i}", source="met", institution="The Metropolitan Museum of Art", query=q,
                       title=o.get("title", ""), date=o.get("objectDate", ""), page_url=o.get("objectURL", ""),
                       thumb_url=o.get("primaryImageSmall") or o["primaryImage"], image_url=o["primaryImage"],
                       licence="Public domain (isPublicDomain: true)"))
    return out


BAD_CREDIT = re.compile(r"courtesy|©|copyright|getty|reuters|associated press|\bAP\b", re.I)


def nasa(q, n):
    u = "https://images-api.nasa.gov/search?" + urllib.parse.urlencode({"q": q, "media_type": "image"})
    d = get(u) or {}
    out = []
    for it in (d.get("collection") or {}).get("items", []):
        if len(out) >= n:
            break
        m = it["data"][0]
        credit = " ".join(str(m.get(k, "")) for k in ("photographer", "secondary_creator")).strip()
        desc = m.get("description", "")
        # a third party's picture hosted by NASA is not a US government work
        if BAD_CREDIT.search(credit) or BAD_CREDIT.search(desc[-300:]):
            continue
        if credit and "nasa" not in credit.lower():
            continue
        links = {l.get("href", "").rsplit("~", 1)[-1]: l for l in it.get("links", [])}
        thumb = next((l["href"] for k, l in links.items() if k.startswith("thumb")), None)
        large = next((l for k, l in links.items() if k.startswith("large")), None) or \
            next((l for k, l in links.items() if k.startswith("medium")), None)
        orig = next((l for k, l in links.items() if k.startswith("orig")), None)
        if not thumb:
            continue
        nid = m["nasa_id"]
        out.append(row(id=f"nasa_{nid}", source="nasa", institution="NASA", query=q, title=m.get("title", ""),
                       date=(m.get("date_created") or "")[:10],
                       page_url=f"https://images.nasa.gov/details/{urllib.parse.quote(nid)}",
                       thumb_url=thumb, image_url=(orig or large or {}).get("href", ""),
                       alt_url=(large or {}).get("href", ""),
                       width=int((orig or {}).get("width") or 0), height=int((orig or {}).get("height") or 0),
                       credit=credit, licence="Public domain (NASA media usage guidelines; US government work)"))
    return out


PD_OK = re.compile(r"^(cc0|public domain|pd\b|pd-)", re.I)


def wiki(q, n):
    u = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query", "format": "json", "generator": "search", "gsrsearch": q + " filetype:bitmap",
        "gsrnamespace": 6, "gsrlimit": min(50, n * 3), "prop": "imageinfo",
        "iiprop": "url|size|extmetadata|mime", "iiurlwidth": 480})
    d = get(u) or {}
    time.sleep(2.5)                                 # be gentle with Commons between queries
    out = []
    for p in (d.get("query") or {}).get("pages", {}).values():
        if len(out) >= n:
            break
        ii = (p.get("imageinfo") or [{}])[0]
        em = ii.get("extmetadata", {})
        lic = em.get("LicenseShortName", {}).get("value", "")
        if not PD_OK.search(lic) or em.get("AttributionRequired", {}).get("value", "false") == "true":
            continue
        if ii.get("mime") not in ("image/jpeg", "image/png", "image/tiff"):
            continue
        w, h = ii.get("width", 0), ii.get("height", 0)
        if min(w, h) < 900:
            continue
        title = p["title"][5:]                      # drop "File:"
        out.append(row(id="wiki_" + re.sub(r"[^A-Za-z0-9]+", "_", title)[:60] + f"_{p['pageid']}", source="wiki",
                       institution="Wikimedia Commons", query=q, title=title,
                       date=strip_html(em.get("DateTimeOriginal", {}).get("value", ""))[:40],
                       page_url=ii.get("descriptionurl", ""), thumb_url=ii.get("thumburl", ""),
                       image_url=ii.get("url", ""), width=w, height=h, licence=lic,
                       credit=strip_html(em.get("Artist", {}).get("value", ""))[:120]))
    return out


SOURCES = {"cma": cma, "met": met, "nasa": nasa, "wiki": wiki}


# ---------- commands

def load(out):
    cands = {}
    p = out / "candidates.jsonl"
    if p.exists():
        for line in p.read_text().splitlines():
            if line.strip():
                c = json.loads(line)
                cands.setdefault(c["id"], c)
    return cands


def search(args):
    out = Path(args.out)
    (out / "thumbs").mkdir(parents=True, exist_ok=True)
    have = load(out)
    new = []
    for s in args.sources.split(","):
        if s not in SOURCES:
            sys.exit(f"unknown source {s!r}; use {','.join(SOURCES)}")
        got = 0
        for q in args.queries:
            for c in SOURCES[s](q, args.limit):
                if c["id"] not in have:
                    have[c["id"]] = c
                    new.append(c)
                    got += 1
        print(f"{s}: {got} new candidates", flush=True)
    with open(out / "candidates.jsonl", "a") as f:
        for c in new:
            f.write(json.dumps(c) + "\n")

    def thumb(c):
        p = out / "thumbs" / f"{safe_id(c['id'])}.jpg"
        if p.exists() and p.stat().st_size > 0:
            return
        data = get(c["thumb_url"], raw=True)
        if data:
            p.write_bytes(data)
        if c["source"] == "wiki":
            time.sleep(0.5)

    wiki_rows = [c for c in new if c["source"] == "wiki"]
    rest = [c for c in new if c["source"] != "wiki"]
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(thumb, rest))
    for c in wiki_rows:
        thumb(c)
    print(f"{len(new)} new, {len(have)} in {out / 'candidates.jsonl'}; previews in {out / 'thumbs'}")


def target(c, out):
    url = c["image_url"]
    if c["source"] == "wiki" and "px-" in c.get("thumb_url", "") and min(c["width"], c["height"]) > 0 \
            and max(c["width"], c["height"]) > 3840:
        url = re.sub(r"/\d+px-", "/3840px-", c["thumb_url"]).split("?")[0]   # Wikimedia's standard sizes
    if c["source"] == "nasa" and url.lower().endswith((".tif", ".tiff")) and c.get("alt_url"):
        url = c["alt_url"]
    ext = Path(urllib.parse.urlparse(url).path).suffix.lower() or ".jpg"
    return url, out / FOLDER[c["source"]] / f"{safe_id(c['id'])}{ext}"


def fetch(args):
    out = Path(args.out)
    cands = load(out)
    ids = list(cands) if args.all else args.ids
    unknown = [i for i in ids if i not in cands]
    if unknown:
        print("not in candidates.jsonl:", ", ".join(unknown))
    todo = [cands[i] for i in ids if i in cands]

    def one(c):
        url, path = target(c, out)
        if path.exists() and path.stat().st_size > 0:
            return f"{c['id']} already there"
        path.parent.mkdir(parents=True, exist_ok=True)
        data = get(url, timeout=300, raw=True, tries=2 if c["source"] != "wiki" else 4)
        if c["source"] == "wiki":
            time.sleep(2)
        if not data:
            return f"{c['id']} FAILED"
        path.write_bytes(data)
        return f"{c['id']} {len(data) // 1024} KB -> {path}"

    for group, workers in (([c for c in todo if c["source"] != "wiki"], 4), ([c for c in todo if c["source"] == "wiki"], 1)):
        with ThreadPoolExecutor(workers) as ex:
            for line in ex.map(one, group):
                print(line, flush=True)


def sheet(args):
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print("Pillow is not installed (pip install pillow); no sheet made.")
        return
    out = Path(args.out)
    cands = [c for c in load(out).values() if not args.query or c["query"] == args.query]
    cands = [c for c in cands if (out / "thumbs" / f"{safe_id(c['id'])}.jpg").exists()]
    if not cands:
        sys.exit("no previews to show")
    S, cols = 220, args.cols
    rows = (len(cands) + cols - 1) // cols
    img = Image.new("RGB", (cols * S, rows * (S + 30)), (24, 24, 24))
    d = ImageDraw.Draw(img)
    for k, c in enumerate(cands):
        x, y = (k % cols) * S, (k // cols) * (S + 30)
        try:
            t = Image.open(out / "thumbs" / f"{safe_id(c['id'])}.jpg").convert("RGB")
            t.thumbnail((S - 6, S - 6))
            img.paste(t, (x + (S - t.width) // 2, y + (S - t.height) // 2))
        except Exception:  # noqa: BLE001  (a broken preview just stays blank)
            pass
        d.text((x + 4, y + S + 2), c["id"][:34], fill=(230, 230, 230))
        date = (c.get("date") or "").replace("\u2013", "-").replace("\u2014", "-")   # the default font has no dashes
        d.text((x + 4, y + S + 15), date[:34], fill=(150, 150, 150))
    img.save(args.dest, quality=88)
    print(f"{len(cands)} previews -> {args.dest}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("queries", nargs="+")
    s.add_argument("--sources", default="cma,met,nasa,wiki")
    s.add_argument("--limit", type=int, default=40, help="candidates per query per source")
    s.add_argument("--out", default="sources")
    f = sub.add_parser("fetch")
    f.add_argument("out")
    f.add_argument("ids", nargs="*")
    f.add_argument("--all", action="store_true")
    h = sub.add_parser("sheet")
    h.add_argument("out")
    h.add_argument("dest")
    h.add_argument("--query")
    h.add_argument("--cols", type=int, default=8)
    args = ap.parse_args()
    {"search": search, "fetch": fetch, "sheet": sheet}[args.cmd](args)


if __name__ == "__main__":
    main()
