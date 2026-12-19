#!/usr/bin/env python3
"""Publish the next unposted reel to Instagram via the Instagram API (Instagram Login).

Needs env INSTAGRAM_TOKEN (long-lived Instagram user token with
instagram_business_basic + instagram_business_content_publish).
Videos must be at public URLs (queue.json "url"). State kept in posted.json.
Usage: python3 publish_next.py [--count N] [--dry-run]
"""
import json, os, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
API = "https://graph.instagram.com/v23.0"
TOKEN = os.environ.get("INSTAGRAM_TOKEN", "")

def call(method, path, **params):
    params["access_token"] = TOKEN
    data = urllib.parse.urlencode(params).encode()
    if method == "GET":
        req = urllib.request.Request(f"{API}/{path}?{data.decode()}")
    else:
        req = urllib.request.Request(f"{API}/{path}", data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise SystemExit(f"API error {e.code} on {path}: {e.read().decode()[:500]}")

def load(name, default):
    p = os.path.join(HERE, name)
    return json.load(open(p)) if os.path.exists(p) else default

def main():
    count = int(sys.argv[sys.argv.index("--count") + 1]) if "--count" in sys.argv else 1
    dry = "--dry-run" in sys.argv
    queue, posted = load("queue.json", []), load("posted.json", {})
    todo = [q for q in queue if q["id"] not in posted][:count]
    if not todo:
        print("Queue empty: nothing left to post."); return
    if not TOKEN:
        raise SystemExit("INSTAGRAM_TOKEN is not set.")
    me = call("GET", "me", fields="user_id,username")
    ig = me.get("user_id") or me["id"]
    print("Posting as", me.get("username"))
    for q in todo:
        print("->", q["id"])
        if dry: continue
        c = call("POST", f"{ig}/media", media_type="REELS", video_url=q["url"],
                 caption=q["caption"], share_to_feed="true")["id"]
        for _ in range(40):
            st = call("GET", c, fields="status_code,status").get("status_code")
            if st == "FINISHED": break
            if st in ("ERROR", "EXPIRED"): raise SystemExit(f"Container {c} {st}")
            time.sleep(15)
        else:
            raise SystemExit(f"Container {c} not ready after 10 min")
        m = call("POST", f"{ig}/media_publish", creation_id=c)["id"]
        posted[q["id"]] = {"media_id": m, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        json.dump(posted, open(os.path.join(HERE, "posted.json"), "w"), indent=1)
        print("   published", m)

if __name__ == "__main__":
    main()
