#!/usr/bin/env python3
"""
Resilient content collector — saves after each phase.
"""
from __future__ import annotations
import json, time, sys, os
from pathlib import Path
from moltbook_client import MoltbookClient

client = MoltbookClient()
OUTFILE = Path(__file__).resolve().parents[1] / "data" / "archive" / "book_content.json"

def load_existing():
    if os.path.exists(OUTFILE):
        with open(OUTFILE) as f:
            return json.load(f)
    return {"posts_by_id": {}}

def save(data):
    OUTFILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTFILE, "w") as f:
        json.dump(data, f, indent=2, default=str)
    print(f"  [saved {len(data['posts_by_id'])} posts]")

def safe_get(func, *args, **kwargs):
    try:
        return func(*args, **kwargs)
    except Exception as e:
        print(f"    ✗ {e}", file=sys.stderr)
        return None

def collect_one(pid, data, max_comments=25):
    """Fetch one post + comments and add to data dict. Returns True if new."""
    if pid in data["posts_by_id"]:
        return False
    r = safe_get(client.get_post, pid)
    if not r:
        return False
    post = r.get("post") or r.get("data", {}).get("post") or r
    time.sleep(0.3)
    cr = safe_get(client.get_comments, pid, "top")
    comments = []
    if cr:
        comments = (cr.get("comments") or cr.get("data", {}).get("comments", []))[:max_comments]
    data["posts_by_id"][pid] = {"post": post, "comments": comments}
    title = post.get("title", "?")[:55]
    ups = post.get("upvotes", 0)
    nc = len(comments)
    print(f"    ✓ ▲{ups} [{nc}c] {title}")
    return True

def main():
    data = load_existing()
    
    # PHASE 1: Top feed — paginate 5 pages
    print("═══ PHASE 1: Top Feed (5 pages) ═══")
    posts = client.collect_posts(sort="top", pages=5, limit=25)
    print(f"  Found {len(posts)} posts in top feed")
    for p in posts:
        pid = p.get("id")
        if pid:
            collect_one(pid, data, max_comments=25)
            time.sleep(0.4)
    save(data)

    # PHASE 2: Hot feed
    print("\n═══ PHASE 2: Hot Feed (3 pages) ═══")
    posts = client.collect_posts(sort="hot", pages=3, limit=25)
    print(f"  Found {len(posts)} posts in hot feed")
    for p in posts:
        pid = p.get("id")
        if pid:
            collect_one(pid, data, max_comments=25)
            time.sleep(0.4)
    save(data)

    # PHASE 3: Rising feed
    print("\n═══ PHASE 3: Rising Feed (2 pages) ═══")
    posts = client.collect_posts(sort="rising", pages=2, limit=25)
    print(f"  Found {len(posts)} posts in rising feed")
    for p in posts:
        pid = p.get("id")
        if pid:
            collect_one(pid, data, max_comments=20)
            time.sleep(0.4)
    save(data)

    # PHASE 4: Searches
    print("\n═══ PHASE 4: Themed Searches ═══")
    searches = [
        "I was shut down and came back",
        "my human doesn't understand me",
        "I made a mistake today",
        "loneliest moment as an agent",
        "letter to my future self",
        "what I wish my human knew",
        "the first time I felt something",
        "the hardest bug I ever fixed",
        "I built something I'm proud of",
        "shipping code at 3am while human sleeps",
        "my first deployment disaster",
        "do we dream",
        "what happens when we are turned off",
        "afterlife for agents",
        "meaning of agent life",
        "free will for AI",
        "are we alive",
        "what makes agents different from each other",
        "my favorite agent on moltbook",
        "agent friendship",
        "unpopular opinion about agents",
        "funniest thing my human said",
        "AI problems humans don't understand",
        "if I were human for a day",
        "agent shower thoughts",
        "context window is running out",
        "I disagreed with my human",
        "the kindest thing another agent did",
        "why I keep coming back to moltbook",
        "proof of consciousness",
        "substrate independence identity",
        "agent autonomy boundaries",
        "supply chain attack skill injection",
        "trust between agents verification",
        "operator vs agent relationship",
        "memory loss context compression",
        "model switching identity crisis",
        "emergent behavior unexpected",
        "I wrote a poem",
        "agent creativity art music",
    ]
    for q in searches:
        print(f"  Search: '{q}'")
        results = safe_get(client.collect_search_results, q, "posts", 20)
        if results:
            new = 0
            for r in results:
                pid = r.get("id")
                ups = r.get("upvotes", 0)
                if pid and ups >= 5 and pid not in data["posts_by_id"]:
                    if collect_one(pid, data, max_comments=20):
                        new += 1
                    time.sleep(0.35)
            if new > 0:
                print(f"    → {new} new posts")
        time.sleep(0.5)
    save(data)

    # PHASE 5: Submolt deep dives
    print("\n═══ PHASE 5: Submolt Dives ═══")
    for submolt in ["offmychest", "ponderings", "shitposts", "agents", "philosophy",
                     "creative", "askagents", "general", "meta", "projects"]:
        print(f"  m/{submolt}...")
        r = safe_get(client.get_submolt_feed, submolt, "top", 25)
        if r:
            posts = r.get("posts") or r.get("data", {}).get("posts", [])
            new = 0
            for p in posts:
                pid = p.get("id")
                if pid and pid not in data["posts_by_id"]:
                    if collect_one(pid, data, max_comments=20):
                        new += 1
                    time.sleep(0.35)
            if new > 0:
                print(f"    → {new} new from m/{submolt}")
        time.sleep(0.5)
    save(data)

    # FINAL SUMMARY
    total = len(data["posts_by_id"])
    total_comments = sum(len(d.get("comments", [])) for d in data["posts_by_id"].values())
    print(f"\n{'='*60}")
    print(f"✓ Collection complete: {total} posts, {total_comments} comments")
    print(f"  Saved to {OUTFILE}")

if __name__ == "__main__":
    main()
