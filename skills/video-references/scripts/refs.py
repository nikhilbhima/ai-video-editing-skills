#!/usr/bin/env python3
"""A plain-folder reference library for video work, for when no reference-library
MCP server is connected. Save links (posts, reels, films, repos, tools) under a
style, read back what is new since a date, and mark each one studied.

The library is a folder (default ./ref-library, or --root, or $REFS_DIR) with one
subfolder per style and an index.json that holds every reference:
id, title, url, style, note, added, studied.

Usage:
  python3 refs.py add https://x.com/someone/status/123 --style launch-films --note "first big moment at 6 s"
  python3 refs.py add https://github.com/owner/repo --style tools --title "owner/repo: beat detection"
  python3 refs.py list                              # everything, grouped by style
  python3 refs.py list --style story-edits --todo   # one style, not studied yet
  python3 refs.py since 2026-03-01                  # added on or after that date
  python3 refs.py done 12 --note "folded into match-cut, The shape"
  options: --root <folder>, --json (on list and since)

Needs: Python 3.10+ and nothing else. It never downloads or fetches anything.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import tempfile
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

INDEX = "index.json"
# Share and tracking parameters that do not change what a link points to.
TRACKING = {"fbclid", "gclid", "igsh", "igshid", "si", "ref_src", "ref_url", "mc_cid", "mc_eid"}
X_HOSTS = {"x.com", "twitter.com", "mobile.twitter.com", "mobile.x.com", "www.x.com", "www.twitter.com"}


def root_dir(a):
    return a.root or os.environ.get("REFS_DIR") or "ref-library"


def load(root):
    path = os.path.join(root, INDEX)
    if not os.path.exists(path):
        return {"version": 1, "refs": []}
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        sys.exit(f"could not read {path}: {e}. Fix the file by hand; refs.py will not overwrite it.")
    if not isinstance(data, dict) or not isinstance(data.get("refs"), list):
        sys.exit(f"{path} has no 'refs' list. Fix the file by hand; refs.py will not overwrite it.")
    return data


def save(root, data):
    os.makedirs(root, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=root, prefix=".index-", suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, os.path.join(root, INDEX))


def slug(s):
    out = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    if not out:
        sys.exit(f"'{s}' is not a usable style name: use letters or numbers, e.g. launch-films")
    return out


def now():
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def clean_url(url):
    """Drop share and tracking parameters from a web link; leave anything else as given."""
    parts = urlsplit(url.strip())
    if parts.scheme not in ("http", "https"):
        return url.strip()
    host = parts.netloc.lower()
    query = []
    for k, v in parse_qsl(parts.query, keep_blank_values=True):
        if k.lower().startswith("utm_") or k.lower() in TRACKING:
            continue
        if host in X_HOSTS and k in ("s", "t"):
            continue
        query.append((k, v))
    return urlunsplit((parts.scheme.lower(), host, parts.path, urlencode(query), parts.fragment))


def url_key(url):
    """The same link written two ways gives the same key (for the duplicate check)."""
    parts = urlsplit(clean_url(url))
    if parts.scheme not in ("http", "https"):
        return url.strip()
    host = re.sub(r"^(www|mobile|m)\.", "", parts.netloc)
    if host == "twitter.com":
        host = "x.com"
    return f"{host}{parts.path.rstrip('/')}?{parts.query}".rstrip("?")


def default_title(url):
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https"):
        return os.path.basename(url.rstrip("/")) or url
    host = re.sub(r"^(www|mobile|m)\.", "", parts.netloc)
    path = parts.path.strip("/")
    m = re.match(r"([^/]+)/status/(\d+)", path)
    if host in ("x.com", "twitter.com") and m:
        return f"X post by @{m.group(1)}"
    if host == "github.com" and path:
        return "github.com/" + "/".join(path.split("/")[:2])
    video = dict(parse_qsl(parts.query)).get("v") if host == "youtube.com" else None
    if host == "youtu.be" and path:
        video = path.split("/")[0]
    if video:
        return f"YouTube video {video}"
    title = f"{host}/{path}" if path else host
    return title if len(title) <= 80 else title[:77] + "..."


def find(data, ref_id):
    m = re.fullmatch(r"#?(\d+)", ref_id.strip())
    if not m:
        sys.exit(f"'{ref_id}' is not an id; ids are numbers, e.g. 12 or #12")
    for r in data["refs"]:
        if r.get("id") == int(m.group(1)):
            return r
    sys.exit(f"no reference #{m.group(1)}; run `refs.py list` to see the ids")


def folder(root, r):
    return os.path.join(root, r["style"], f"{r['id']:03d}")


def line(r):
    state = f"studied {r['studied'][:10]}" if r.get("studied") else "to study"
    out = f"  #{r['id']:<4} {r['added'][:10]}  {state:<18} {r['title']}\n        {r['url']}"
    if r.get("note"):
        out += "\n        note: " + r["note"].replace("\n", "\n              ")
    return out


def show(refs, as_json, root, empty):
    if as_json:
        print(json.dumps([dict(r, folder=folder(root, r)) for r in refs], indent=2, ensure_ascii=False))
        return
    if not refs:
        print(empty)
        return
    by_style = {}
    for r in refs:
        by_style.setdefault(r["style"], []).append(r)
    for style in sorted(by_style):
        print(f"{style} ({len(by_style[style])})")
        for r in by_style[style]:
            print(line(r))
    todo = sum(1 for r in refs if not r.get("studied"))
    print(f"\n{len(refs)} reference(s), {todo} not studied yet")


def cmd_add(a):
    root = root_dir(a)
    data = load(root)
    url = clean_url(a.url)
    key = url_key(url)
    for r in data["refs"]:
        if url_key(r["url"]) == key:
            print(f"already saved as #{r['id']} in {r['style']}: {r['title']} (nothing changed)")
            return
    style = slug(a.style)
    ref_id = max((r.get("id", 0) for r in data["refs"]), default=0) + 1
    r = {"id": ref_id, "title": (a.title or default_title(url)).strip(), "url": url, "style": style,
         "note": (a.note or "").strip(), "added": now(), "studied": None}
    data["refs"].append(r)
    os.makedirs(os.path.join(root, style), exist_ok=True)
    save(root, data)
    print(f"#{ref_id} saved to {style}: {r['title']}")
    print(f"study files for it go in {folder(root, r)}/")


def cmd_list(a):
    root = root_dir(a)
    refs = load(root)["refs"]
    if a.style:
        refs = [r for r in refs if r["style"] == slug(a.style)]
    if a.todo:
        refs = [r for r in refs if not r.get("studied")]
    show(sorted(refs, key=lambda r: r["id"]), a.json, root, "no references match" if (a.style or a.todo) else
         f"no references yet in {root}/; save one with: refs.py add <url> --style <style>")


def cmd_since(a):
    try:
        day = dt.date.fromisoformat(a.date)
    except ValueError:
        sys.exit(f"'{a.date}' is not a date; write it as YYYY-MM-DD")
    root = root_dir(a)
    refs = [r for r in load(root)["refs"] if r["added"][:10] >= day.isoformat()]
    show(sorted(refs, key=lambda r: r["added"]), a.json, root, f"nothing added since {day.isoformat()}")


def cmd_done(a):
    root = root_dir(a)
    data = load(root)
    r = find(data, a.id)
    if r.get("studied") and not a.note:
        print(f"#{r['id']} was already marked studied on {r['studied'][:10]} (nothing changed)")
        return
    if not r.get("studied"):
        r["studied"] = now()
    if a.note:
        r["note"] = (r.get("note", "") + "\n" + a.note.strip()).strip()
    save(root, data)
    print(f"#{r['id']} marked studied: {r['title']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", help="the library folder (default ./ref-library or $REFS_DIR)")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--root", default=argparse.SUPPRESS, help="the library folder (default ./ref-library or $REFS_DIR)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("add", parents=[common], help="save a link (or a local file path) under a style")
    p.add_argument("url")
    p.add_argument("--style", required=True, help="e.g. launch-films, story-edits, tools")
    p.add_argument("--note", help="why it was saved, in the user's words")
    p.add_argument("--title", help="a real title, after reading the post or page")
    p.set_defaults(fn=cmd_add)

    p = sub.add_parser("list", parents=[common], help="list references, grouped by style")
    p.add_argument("--style")
    p.add_argument("--todo", action="store_true", help="only those not studied yet")
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_list)

    p = sub.add_parser("since", parents=[common], help="list references added on or after a date")
    p.add_argument("date", help="YYYY-MM-DD")
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_since)

    p = sub.add_parser("done", parents=[common], help="mark a reference studied")
    p.add_argument("id", help="its number, e.g. 12")
    p.add_argument("--note", help="add a line to its note, e.g. where the lesson went")
    p.set_defaults(fn=cmd_done)

    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
