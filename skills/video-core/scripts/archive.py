#!/usr/bin/env python3
"""Search free, no-key archives for footage, pictures and sounds that carry an open licence.

Sources (both free, no account, no key):
  ia         Internet Archive advanced search. Video (mediatype movies), images and audio.
             Only items with a licence statement (the licenseurl field) are returned; most items
             have none and are left out. Outside the Prelinger collection the licence is whatever
             the uploader picked, and some are plainly wrong (TV series and VHS tapes marked CC0),
             so every other row is marked CHECK: open the page and judge before you use it.
             --collection prelinger is the safest place to start.
  openverse  Openverse (openverse.org). Images and audio gathered from Wikimedia Commons, Flickr,
             Freesound, museums and more. No video. Anonymous use: 20 results a page,
             about 100 requests a minute and 1,000 a day. This tool uses the Openverse API
             but is not endorsed or certified by Openverse. Openverse does not verify licences:
             open each landing page before you use a file. Jamendo music found there is marked
             CHECK: Jamendo sells commercial use separately.

Licence filter (--license):
  pd    public domain only: CC0, the Public Domain Mark and the retired CC public domain
        dedication. No credit needed by law (credit anyway in SOURCES.md). Default.
  cc0   CC0 only.
  by    public domain plus CC BY (credit the author on screen or in the description).
  CC BY-SA, ND and NC are never returned: they are not safe for a published or paid film.

Usage:
  python3 archive.py search "steam locomotive" --type video
  python3 archive.py search "typewriter" --source openverse --type image --license cc0 --limit 20
  python3 archive.py search "crowd cheering" --type audio --source all --json found.json
  python3 archive.py search "assembly line" --type video --collection prelinger

Prints one block per result: source, year, licence, title, collection, page URL.
Writes nothing unless --json PATH is given (then a list of result objects with the file
URL, creator and a ready credit line where the source gives one).
Needs: python3 only.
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

UA = "ai-video-editing-skills-archive/1.0 (open source video tools)"
IA_TYPE = {"video": "movies", "image": "image", "audio": "audio"}
IA_LICENCE = {
    "pd": r"licenseurl:*publicdomain*",
    "cc0": r"licenseurl:*publicdomain\/zero*",
    "by": r"(licenseurl:*publicdomain* OR licenseurl:*licenses\/by\/*)",
}
OV_LICENCE = {"pd": "cc0,pdm", "cc0": "cc0", "by": "cc0,pdm,by"}
# Collections whose owner set the licence. Everywhere else the licence is the uploader's claim.
TRUSTED = {"prelinger"}


def urlopen(req, timeout=60):
    """HTTPS with a fallback CA bundle (python.org builds ship without one)."""
    try:
        return urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.URLError as e:
        if "CERTIFICATE_VERIFY_FAILED" not in str(getattr(e, "reason", "")):
            raise
    ctx = None
    try:
        import certifi  # type: ignore
        ctx = ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        if os.path.exists("/etc/ssl/cert.pem"):
            ctx = ssl.create_default_context(cafile="/etc/ssl/cert.pem")
    if ctx is None:
        sys.exit("HTTPS certificate check failed. Run Python's 'Install Certificates.command' "
                 "or `pip install certifi`.")
    return urllib.request.urlopen(req, timeout=timeout, context=ctx)


def get_json(url, tries=2):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    for attempt in range(tries):
        try:
            with urlopen(req) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt + 1 < tries:
                wait = e.headers.get("Retry-After", "3") if e.headers else "3"
                time.sleep(min(30, int(wait)) if wait.isdigit() else 3)
                continue
            raise
        except (urllib.error.URLError, TimeoutError):
            if attempt + 1 < tries:
                time.sleep(3)
                continue
            raise


def short_licence(url):
    u = (url or "").lower()
    if "publicdomain/zero" in u:
        return "CC0"
    if "publicdomain/mark" in u:
        return "Public Domain Mark"
    if "licenses/publicdomain" in u:
        return "CC public domain dedication"
    m = re.search(r"licenses/([a-z-]+)/([\d.]+)", u)
    if m:
        return f"CC {m.group(1).upper()} {m.group(2)}"
    return url or "none"


def plain(text):
    """Titles from Wikimedia arrive as HTML with hidden translated labels; keep the visible text."""
    text = re.sub(r"<div style='display: ?none;'>.*?</div>", " ", str(text or ""), flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text))).strip()


def clean_words(words):
    # Keep letters, digits, spaces, quotes (phrases) and hyphens; drop query syntax.
    words = re.sub(r"[^\w\s\"'-]", " ", words)
    if words.count('"') % 2:
        words = words.replace('"', " ")
    return re.sub(r"\s+", " ", words).strip()


def search_ia(words, kind, licence, limit, collection=None):
    q = f"({clean_words(words)}) AND mediatype:{IA_TYPE[kind]} AND {IA_LICENCE[licence]}"
    q += " AND NOT collection:(deemphasize OR fringe)"
    if collection:
        q += f" AND collection:({clean_words(collection)})"
    params = [("q", q), ("rows", str(limit)), ("page", "1"), ("output", "json")]
    params += [("fl[]", f) for f in ("identifier", "title", "year", "date", "licenseurl",
                                      "collection", "creator")]
    d = get_json("https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(params))
    out = []
    for doc in d.get("response", {}).get("docs", []):
        cols = doc.get("collection") or []
        cols = [cols] if isinstance(cols, str) else cols
        lic = doc.get("licenseurl")
        lic = lic[0] if isinstance(lic, list) else lic
        year = doc.get("year") or str(doc.get("date") or "")[:4]
        creator = doc.get("creator")
        creator = ", ".join(creator) if isinstance(creator, list) else creator
        title = doc.get("title")
        title = title[0] if isinstance(title, list) else title
        ident = doc["identifier"]
        out.append({
            "source": "ia",
            "title": plain(title) or ident,
            "url": f"https://archive.org/details/{ident}",
            "file_list": f"https://archive.org/download/{ident}",
            "licence": short_licence(lic),
            "licence_url": lic,
            "year": str(year or ""),
            "creator": creator or "",
            "collection": ", ".join(c for c in cols if not c.startswith("fav-")),
            "check": "" if TRUSTED.intersection(cols) else "licence is the uploader's claim",
        })
    return out


def search_openverse(words, kind, licence, limit, quiet=False):
    if kind == "video":
        if not quiet:
            print("openverse: has no video; use --source ia for footage.", file=sys.stderr)
        return []
    endpoint = "images" if kind == "image" else "audio"
    out, page, size = [], 1, min(20, limit)       # anonymous requests get at most 20 a page
    while len(out) < limit:
        params = {"q": clean_words(words), "license": OV_LICENCE[licence],
                  "page_size": size, "page": page}
        url = f"https://api.openverse.org/v1/{endpoint}/?" + urllib.parse.urlencode(params)
        d = get_json(url)
        rows = d.get("results", [])
        for r in rows:
            if any(o["url"] == r.get("foreign_landing_url") for o in out):
                continue                                # the same file indexed twice
            out.append({
                "source": f"openverse/{r.get('source', '')}",
                "title": plain(r.get("title")) or r.get("id"),
                "url": r.get("foreign_landing_url") or "",
                "file_url": r.get("url") or "",
                "licence": short_licence(r.get("license_url")) if r.get("license_url")
                else (r.get("license") or "").upper(),
                "licence_url": r.get("license_url") or "",
                "year": "",
                "creator": r.get("creator") or "",
                "credit": r.get("attribution") or "",
                "collection": r.get("source") or "",
                "check": "Jamendo says its free downloads are for personal use only"
                if r.get("source") == "jamendo" else "",
            })
        if len(rows) < size or page >= (d.get("page_count") or 1):
            break
        page += 1
    return out[:limit]


def cmd_search(a):
    results = []
    sources = ["ia", "openverse"] if a.source == "all" else [a.source]
    for src in sources:
        try:
            if src == "ia":
                results += search_ia(a.words, a.type, a.license, a.limit, a.collection)
            else:
                results += search_openverse(a.words, a.type, a.license, a.limit, a.source == "all")
        except (urllib.error.URLError, TimeoutError, ValueError) as e:
            print(f"{src}: request failed ({e}); try again in a minute.", file=sys.stderr)
    if not results:
        print("No results with an open licence. Try fewer or plainer words, another --type, "
              "or --license by.")
    for r in results:
        flag = f"  CHECK: {r['check']}" if r["check"] else ""
        print(f"[{r['source']}] {r['year'] or '----'} | {r['licence']} | {r['title']}")
        if r.get("collection"):
            print(f"    collection: {r['collection']}{flag}")
        print(f"    {r['url']}")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=1, ensure_ascii=False)
        print(f"wrote {len(results)} results to {a.json}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search", help="search by words")
    s.add_argument("words")
    s.add_argument("--source", choices=["ia", "openverse", "all"], default="all")
    s.add_argument("--type", choices=["video", "image", "audio"], default="video")
    s.add_argument("--license", choices=["pd", "cc0", "by"], default="pd")
    s.add_argument("--limit", type=int, default=10, help="results per source (default 10)")
    s.add_argument("--collection", help="Internet Archive collection id, e.g. prelinger")
    s.add_argument("--json", metavar="PATH", help="also write the results to this JSON file")
    a = p.parse_args()
    a.limit = max(1, min(a.limit, 100))
    if not clean_words(a.words):
        sys.exit("Give some words to search for.")
    cmd_search(a)


if __name__ == "__main__":
    main()
