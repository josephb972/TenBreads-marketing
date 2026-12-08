#!/usr/bin/env python3
"""Publish the next due Tenbreads LinkedIn draft to the owner's personal profile.

Usage:
  python3 marketing/scripts/linkedin_post.py            # dry run: shows what would post
  python3 marketing/scripts/linkedin_post.py --publish  # posts at most ONE due draft

Env (never commit these):
  LINKEDIN_ACCESS_TOKEN  OAuth token with scopes openid, profile, w_member_social
  LINKEDIN_AUTHOR_URN    optional, e.g. urn:li:person:AbC123 (looked up if unset)
  LINKEDIN_VERSION       optional API version YYYYMM (default below; bump if LinkedIn sunsets it)

Schedule: linkedin-1 posts on the week's Monday, -2 on Wednesday, -3 on Friday.
Only weeks on or after SINCE are considered, so old drafts are never posted.
Posted files are recorded in marketing/content/posted-log.csv (prevents double posts).
Exit codes: 0 ok or nothing due, 2 missing token, 3 API error (token expired etc).
"""
import csv, datetime as dt, json, os, re, sys, urllib.request, urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "content"
LOG = ROOT / "posted-log.csv"
SINCE = dt.date(2026, 12, 7)
OFFSET = {"1": 0, "2": 2, "3": 4}
VERSION = os.environ.get("LINKEDIN_VERSION", "202609")
API = "https://api.linkedin.com"
RESERVED = r'\()[]{}<>@|~_*'


def posted():
    if not LOG.exists():
        return set()
    with LOG.open() as f:
        return {r["file"] for r in csv.DictReader(f)}


def due(today):
    done = posted()
    out = []
    for d in sorted(ROOT.glob("????-??-??")):
        try:
            week = dt.date.fromisoformat(d.name)
        except ValueError:
            continue
        if week < SINCE:
            continue
        for p in sorted(d.glob("linkedin-*.md")):
            m = re.match(r"linkedin-(\d)-", p.name)
            if not m or m.group(1) not in OFFSET:
                continue
            when = week + dt.timedelta(days=OFFSET[m.group(1)])
            rel = str(p.relative_to(ROOT))
            if when <= today and rel not in done:
                out.append((when, rel, p))
    return sorted(out)


def body(path):
    lines = path.read_text().splitlines()
    keep = [l for l in lines if not l.startswith("# ") and not l.startswith("Status:")]
    text = "\n".join(keep).strip()
    return re.sub(r"\n{3,}", "\n\n", text)


def escape(text):
    return "".join("\\" + c if c in RESERVED else c for c in text)


def call(method, path, token, payload=None, extra=None):
    h = {"Authorization": f"Bearer {token}", "LinkedIn-Version": VERSION,
         "X-Restli-Protocol-Version": "2.0.0", "Content-Type": "application/json"}
    h.update(extra or {})
    req = urllib.request.Request(API + path, method=method, headers=h,
                                 data=json.dumps(payload).encode() if payload else None)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.headers, r.read().decode()


def main():
    publish = "--publish" in sys.argv
    today = dt.datetime.now(dt.timezone.utc).date()
    items = due(today)
    if not items:
        print("Nothing due.")
        return 0
    when, rel, path = items[0]
    text = body(path)
    print(f"Next: {rel} (scheduled {when}), {len(text)} chars, {len(items)} due in total")
    if len(text) > 3000:
        print("ERROR: post exceeds 3000 characters"); return 3
    if not publish:
        print("--- dry run, not posting ---\n" + text); return 0
    token = os.environ.get("LINKEDIN_ACCESS_TOKEN")
    if not token:
        print("ERROR: LINKEDIN_ACCESS_TOKEN is not set"); return 2
    try:
        author = os.environ.get("LINKEDIN_AUTHOR_URN")
        if not author:
            _, raw = call("GET", "/v2/userinfo", token)
            author = "urn:li:person:" + json.loads(raw)["sub"]
        payload = {"author": author, "commentary": escape(text), "visibility": "PUBLIC",
                   "distribution": {"feedDistribution": "MAIN_FEED", "targetEntities": [],
                                    "thirdPartyDistributionChannels": []},
                   "lifecycleState": "PUBLISHED", "isReshareDisabledByAuthor": False}
        headers, _ = call("POST", "/rest/posts", token, payload)
    except urllib.error.HTTPError as e:
        print(f"ERROR: LinkedIn API {e.code}: {e.read().decode()[:300]}")
        return 3
    new = not LOG.exists()
    with LOG.open("a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["file", "scheduled", "posted_at_utc", "post_id"])
        w.writerow([rel, when, dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                    headers.get("x-restli-id", "")])
    print(f"Posted {rel} as {headers.get('x-restli-id', '?')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
