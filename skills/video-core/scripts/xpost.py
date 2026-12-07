#!/usr/bin/env python3
"""Read a public X (Twitter) post or profile without logging in, through the
free fxtwitter API: text, author, date, likes, reposts, replies, views, and
the media URLs (a video URL can go straight into study.py).

Use it to read the post a film will quote, to see how other launch films did
(views and likes), and to grab a reference video.

Usage:
  python3 xpost.py https://x.com/someone/status/1234567890
  python3 xpost.py 1234567890
  python3 xpost.py --user someone          # profile: bio, followers, posts count
  python3 xpost.py <url> --json            # the raw API answer

Needs: python3 (no key). It never logs in and never posts.
"""
import argparse
import json
import os
import re
import ssl
import sys
import urllib.error
import urllib.request

API = "https://api.fxtwitter.com"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "ai-video-editing-skills/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code} from fxtwitter for {url} (deleted, private, or wrong id?)")
    except urllib.error.URLError as e:
        if "CERTIFICATE_VERIFY_FAILED" not in str(e.reason):
            sys.exit(f"network error: {e.reason}")
    ctx = None
    try:
        import certifi  # type: ignore
        ctx = ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        if os.path.exists("/etc/ssl/cert.pem"):
            ctx = ssl.create_default_context(cafile="/etc/ssl/cert.pem")
    if ctx is None:
        sys.exit("HTTPS certificate check failed; `pip install certifi`.")
    with urllib.request.urlopen(req, timeout=30, context=ctx) as r:
        return json.loads(r.read())


def num(v):
    return f"{v:,}" if isinstance(v, int) else str(v)


def show_post(t):
    a = t.get("author") or {}
    print(f"@{a.get('screen_name')} ({a.get('name')}), {t.get('created_at')}")
    print(t.get("text", "").strip())
    print(f"likes {num(t.get('likes'))}  reposts {num(t.get('retweets'))}  replies {num(t.get('replies'))}  "
          f"views {num(t.get('views'))}  bookmarks {num(t.get('bookmarks'))}")
    media = t.get("media") or {}
    for v in media.get("videos") or []:
        print(f"video {v.get('width')}x{v.get('height')} {v.get('duration', '?')}s: {v.get('url')}")
    for p in media.get("photos") or []:
        print(f"photo: {p.get('url')}")
    q = t.get("quote")
    if q:
        print("\nquoting:")
        show_post(q)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("post", nargs="?", help="post URL or numeric id")
    ap.add_argument("--user", help="a handle, to read the profile")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.user:
        d = get(f"{API}/{a.user.lstrip('@')}")
        if a.json:
            print(json.dumps(d, indent=1, ensure_ascii=False))
            return
        u = d.get("user") or {}
        print(f"@{u.get('screen_name')} ({u.get('name')}): {u.get('description', '').strip()}")
        print(f"followers {num(u.get('followers'))}  following {num(u.get('following'))}  posts {num(u.get('tweets'))}  joined {u.get('joined')}")
        return
    if not a.post:
        ap.error("give a post URL/id or --user")
    m = re.search(r"(\d{6,})", a.post)
    if not m:
        sys.exit("could not find a post id in that")
    d = get(f"{API}/status/{m.group(1)}")
    if a.json:
        print(json.dumps(d, indent=1, ensure_ascii=False))
        return
    t = d.get("tweet")
    if not t:
        sys.exit(f"no post in the answer: {str(d)[:200]}")
    show_post(t)


if __name__ == "__main__":
    main()
