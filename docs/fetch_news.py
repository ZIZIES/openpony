#!/usr/bin/env python3
"""pulls linux and bsd headlines from rss into news.json. stdlib only.

usage: python3 docs/fetch_news.py
"project" and "releases" in news.json are written by hand and never touched here.
"""
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urljoin

OUT = Path(__file__).with_name("news.json")
KEEP = 40                   # headlines kept in total
PER_FEED = 12               # max taken from one feed per run
MAX_BYTES = 4 * 1024 * 1024

LINUXY = r"linux|kernel|mesa|wayland|debian|ubuntu|fedora|opensuse|gentoo|openwrt|systemd|coreutils|gcc|glibc"
BSDISH = r"bsd|hammer2"

# (name, feed url, default tag, title must match, title must not match)
FEEDS = [
    ("Phoronix",         "https://www.phoronix.com/rss.php",       "linux",     LINUXY + "|" + BSDISH, None),
    ("LWN",              "https://lwn.net/headlines/rss",          "linux",     LINUXY + "|" + BSDISH, r"^security updates|weekly edition"),
    ("FreeBSD",          "https://www.freebsd.org/news/feed.xml",  "freebsd",   None,                  r"^new committer"),
    ("OpenBSD Journal",  "https://undeadly.org/cgi?action=rss",    "openbsd",   None,                  None),
    ("DragonFly Digest", "https://www.dragonflydigest.com/feed/",  "dragonfly", r"dragonfly|hammer",   None),
]

# a title that names a bsd beats the feed's default tag
TAGS = [
    ("dragonfly", r"dragonfly|hammer2"),
    ("netbsd",    r"netbsd|pkgsrc"),
    ("openbsd",   r"openbsd|openssh"),
    ("freebsd",   r"freebsd|ghostbsd|hyprbsd"),
]


def tag_for(title, default):
    for tag, pattern in TAGS:
        if re.search(pattern, title, re.I):
            return tag
    return default


def parse_date(text):
    text = text.strip()
    try:
        d = parsedate_to_datetime(text)
    except (TypeError, ValueError):
        d = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return d.astimezone(timezone.utc)


def parse_feed(raw, feed):
    name, base, default, want, skip = feed
    items = []
    for node in ET.fromstring(raw).iter():
        if node.tag.split("}")[-1] != "item":
            continue
        field = {c.tag.split("}")[-1]: (c.text or "") for c in node}
        title = " ".join(re.sub(r"^\[\$\]\s*", "", field.get("title", "").strip()).split())
        link = urljoin(base, field.get("link", "").strip())
        when = field.get("pubDate") or field.get("date")
        if not title or not when or not link.startswith("https://"):
            continue
        if want and not re.search(want, title, re.I):
            continue
        if skip and re.search(skip, title, re.I):
            continue
        try:
            date = parse_date(when).date().isoformat()
        except ValueError:
            continue
        items.append({"date": date, "tag": tag_for(title, default),
                      "title": title, "source": name, "url": link})
        if len(items) == PER_FEED:
            break
    return items


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "openpony-news/0.1 (+https://github.com/ZIZIES/openpony)"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read(MAX_BYTES)


def merge(old, new):
    """old entries win on the same url, so hand-written notes survive."""
    seen = {item["url"]: item for item in new}
    seen.update({item["url"]: item for item in old})
    ranked = sorted(seen.values(), key=lambda i: i["date"], reverse=True)

    # linux is loud. keep the 4 newest of each bsd no matter how old they are
    kept, count = [], {}
    for item in ranked:
        n = count[item["tag"]] = count.get(item["tag"], 0) + 1
        if item["tag"] != "linux" and n <= 4:
            kept.append(item)
    for item in ranked:
        if len(kept) >= KEEP:
            break
        if item not in kept:
            kept.append(item)
    return sorted(kept, key=lambda i: i["date"], reverse=True)


def main():
    data = json.loads(OUT.read_text(encoding="utf-8"))
    new, failed = [], 0
    for feed in FEEDS:
        try:
            got = parse_feed(fetch(feed[1]), feed)
            new += got
            print(f"{feed[0]}: {len(got)}")
        except Exception as e:      # one dead feed shouldn't kill the rest
            failed += 1
            print(f"{feed[0]}: failed: {e}", file=sys.stderr)
    if failed == len(FEEDS):
        print("every feed failed, leaving news.json alone", file=sys.stderr)
        return 0
    data["news"] = merge(data["news"], new)
    data["updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
