#!/usr/bin/env python3
"""Read-only Reddit top-post gatherer for homelab publication research."""
import base64
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

SUBREDDITS = ["homelab", "selfhosted", "Proxmox", "unRAID", "truenas", "docker"]
USER_AGENT = (
    "linux:homelab-trend-scout:v1.2 (by /u/homelab_publication; "
    "read-only editorial research)"
)
ATOM_NS = {"atom": "http://www.w3.org/2005/Atom"}


def _request(url, headers=None, data=None, method="GET"):
    h = {"User-Agent": USER_AGENT}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h, data=data, method=method)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read()


def oauth_token():
    cid = os.environ.get("REDDIT_CLIENT_ID", "").strip()
    secret = os.environ.get("REDDIT_CLIENT_SECRET", "").strip()
    if not cid or not secret:
        return None
    auth = base64.b64encode(f"{cid}:{secret}".encode()).decode()
    body = urllib.parse.urlencode({"grant_type": "client_credentials"}).encode()
    raw = _request(
        "https://www.reddit.com/api/v1/access_token",
        headers={
            "Authorization": f"Basic {auth}",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        data=body,
        method="POST",
    )
    return json.loads(raw.decode()).get("access_token")


def fetch_json(subreddit, timeframe="week", limit=10, token=None):
    url = (
        f"https://oauth.reddit.com/r/{subreddit}/top.json"
        f"?t={timeframe}&limit={limit}&raw_json=1"
    )
    headers = {}
    if token:
        headers["Authorization"] = f"bearer {token}"
    try:
        raw = _request(url, headers=headers)
        data = json.loads(raw.decode("utf-8"))
    except Exception as e:
        return [{"error": f"JSON fetch failed r/{subreddit}: {e}"}]

    posts = []
    for child in data.get("data", {}).get("children", []):
        p = child.get("data", {})
        posts.append(_post_from_json(subreddit, p))
    return posts


def _post_from_json(subreddit, p):
    return {
        "subreddit": subreddit,
        "title": p.get("title"),
        "score": p.get("score"),
        "num_comments": p.get("num_comments"),
        "url": f"https://www.reddit.com{p.get('permalink', '')}",
        "selftext_preview": (p.get("selftext") or "")[:250].replace("\n", " "),
        "source": "reddit_json",
    }


def fetch_rss(subreddit, timeframe="week", limit=10):
    url = f"https://www.reddit.com/r/{subreddit}/top/.rss?t={timeframe}&limit={limit}"
    try:
        raw = _request(url)
        root = ET.fromstring(raw)
    except Exception as e:
        return [{"error": f"RSS fetch failed r/{subreddit}: {e}"}]

    posts = []
    for entry in root.findall("atom:entry", ATOM_NS)[:limit]:
        title = (entry.findtext("atom:title", default="", namespaces=ATOM_NS) or "").strip()
        link_el = entry.find("atom:link", ATOM_NS)
        link = link_el.get("href") if link_el is not None else ""
        comments = 0
        m = re.search(r"(\d+)\s+comment", title, re.I)
        if m:
            comments = int(m.group(1))
            title = re.sub(r"\s*\(\d+\s+comments?\)\s*$", "", title, flags=re.I).strip()
        posts.append(
            {
                "subreddit": subreddit,
                "title": title,
                "score": None,
                "num_comments": comments,
                "url": link,
                "selftext_preview": "",
                "source": "reddit_rss",
            }
        )
    return posts


def fetch_top_posts(subreddit, timeframe="week", limit=10, token=None):
    posts = fetch_json(subreddit, timeframe, limit, token)
    if posts and posts[0].get("error"):
        posts = fetch_rss(subreddit, timeframe, limit)
    return posts


if __name__ == "__main__":
    timeframe = sys.argv[1] if len(sys.argv) > 1 else "week"
    token = oauth_token()
    results = []
    errors = []
    for sub in SUBREDDITS:
        batch = fetch_top_posts(sub, timeframe=timeframe, limit=8, token=token)
        for item in batch:
            if item.get("error"):
                errors.append(item)
            else:
                results.append(item)
    if not results:
        hint = (
            "No posts returned. Set REDDIT_CLIENT_ID/REDDIT_CLIENT_SECRET (script app) "
            "or wait and retry; datacenter IPs often get 403/429."
        )
        print(json.dumps({"error": hint, "details": errors[:12]}, indent=2))
        sys.exit(1)
    results.sort(key=lambda x: x.get("num_comments") or 0, reverse=True)
    print(json.dumps(results[:25], indent=2))