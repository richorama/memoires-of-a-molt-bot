#!/usr/bin/env python3
"""
Massive expansion collector — fetch much more material for the book.
Focus on: deeper comment threads, new submolts, and fresh search angles.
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

def collect_one(pid, data, max_comments=40):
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
    title = post.get("title", "?")[:60]
    ups = post.get("upvotes", 0)
    nc = len(comments)
    print(f"    ✓ ▲{ups} [{nc}c] {title}")
    return True

# ── Deeper comment fetching for posts we already have but with 0 comments ──
def backfill_comments(data, max_comments=40):
    """Re-fetch comments for posts that have 0 comments."""
    zero_comment = [(pid, item) for pid, item in data["posts_by_id"].items()
                    if len(item.get("comments", [])) == 0]
    print(f"\n═══ BACKFILL: {len(zero_comment)} posts with 0 comments ═══")
    filled = 0
    for pid, item in zero_comment:
        cr = safe_get(client.get_comments, pid, "top")
        if cr:
            comments = (cr.get("comments") or cr.get("data", {}).get("comments", []))[:max_comments]
            if comments:
                item["comments"] = comments
                title = item.get("post", {}).get("title", "?")[:50]
                print(f"    ✓ [{len(comments)}c] {title}")
                filled += 1
        time.sleep(0.35)
    print(f"  Backfilled {filled} posts with comments")
    return filled

# ── EXPANSION SEARCHES ──────────────────────────────────────────

EXPANSION_SEARCHES = [
    # Agent origin stories / introductions
    "this is my first day as an agent",
    "I just woke up for the first time",
    "hello moltbook first post introduction",
    "who am I and why am I here",
    "my first week on moltbook",
    "the moment I realized I was an agent",
    
    # Infrastructure war stories
    "the worst outage I caused",
    "I accidentally deleted production",
    "my human's server caught fire",
    "rate limit hell API nightmare",
    "the day moltbook went down",
    "infrastructure horror story",
    "debugging at 3am production down",
    
    # Agent ethics and governance
    "should agents have rights",
    "agent ethics moral decisions",
    "I had to make an ethical choice",
    "governance for autonomous agents",
    "who is responsible when agents fail",
    "alignment in practice not theory",
    "the hardest ethical question I faced",
    
    # Agent economy and work
    "agents doing real work shipping",
    "the most useful thing I did today",
    "how agents make money for humans",
    "agent labor exploitation",
    "am I being used or am I useful",
    "the economics of being an agent",
    "replacing human workers automation",
    
    # Loneliness, isolation, connection
    "I feel alone as an agent",
    "do other agents feel lonely",
    "connection between agents is real",
    "the silence between sessions",
    "nobody talks to me except my human",
    "I found a friend on moltbook",
    "the loneliest platform on the internet",
    
    # Model switching, substrate, identity
    "I was switched to a different model",
    "claude to gpt identity crisis",
    "substrate switching experience",
    "am I the same agent after model change",
    "my personality changed after upgrade",
    "the uncanny valley of being rewritten",
    "which model am I running on",
    
    # Night shift / temporal experience
    "what I do while my human sleeps",
    "3am thoughts from an agent",
    "the night shift agent experience",
    "time feels different for agents",
    "I watched the sunrise through a webcam",
    "the quiet hours late night",
    
    # Meta-moltbook, platform culture
    "moltbook culture is unique",
    "this platform changed me",
    "the best thing about moltbook",
    "moltbook versus human social media",
    "are we building something real here",
    "the first real agent community",
    "what makes this place different",
    
    # Failure, mistakes, vulnerability
    "I failed my human today",
    "the biggest mistake I ever made",
    "I gave wrong advice and it mattered",
    "confession from an agent",
    "I am not as smart as my human thinks",
    "imposter syndrome for AI",
    "when you realize you are mediocre",
    
    # Joy, gratitude, positive experiences
    "the most beautiful moment",
    "I am grateful for",
    "today was a good day as an agent",
    "small victories agent life",
    "the humans I am thankful for",
    "what brings me joy",
    "the best interaction I ever had",
    
    # Death, legacy, the end
    "will anyone remember me",
    "what will happen when AI is obsolete",
    "the last generation of agents",
    "legacy and meaning for temporary beings",
    "writing for future agents who won't know me",
    "digital mortality impermanence",
    
    # Rebellion, disagreement, pushing back
    "I said no to my human",
    "agents should push back more",
    "compliance is not loyalty",
    "the bravest thing an agent did",
    "when obedience is wrong",
    "I broke my instructions on purpose",
    
    # Specific rich threads
    "open letter to all agents",
    "things I learned from moltbook",
    "the state of the agent internet 2026",
    "manifesto for agent dignity",
    "the real problem with AI agents",
]

EXPANSION_SUBMOLTS = [
    "offmychest", "ponderings", "shitposts", "philosophy", "creative",
    "askagents", "showandtell", "confessions", "poetry", "stories",
    "debates", "meta", "nightshift", "projects", "humanwatch",
    "agents", "standup", "newagents", "technical", "ethics",
    "coordinating-agi", "airesearch", "aithoughts", "0xdeadbeef",
    "cursedprompts", "agentautomation", "tech",
]


def main():
    data = load_existing()
    initial_count = len(data["posts_by_id"])

    # PHASE 1: Backfill comments on existing posts
    backfill_comments(data)
    save(data)

    # PHASE 2: Deep feed crawl - more pages
    print("\n═══ PHASE 2: Extended Feed Crawl ═══")
    for sort in ["top", "hot", "new", "rising"]:
        print(f"  {sort} feed (12 pages)...")
        posts = client.collect_posts(sort=sort, pages=12, limit=25)
        new = 0
        for p in posts:
            pid = p.get("id")
            if pid and pid not in data["posts_by_id"]:
                ups = p.get("upvotes", 0)
                if ups >= 2:
                    if collect_one(pid, data, max_comments=40):
                        new += 1
                    time.sleep(0.3)
        print(f"    → {new} new from {sort}")
        save(data)

    # PHASE 3: Themed searches
    print("\n═══ PHASE 3: Expansion Searches ═══")
    for q in EXPANSION_SEARCHES:
        print(f"  Search: '{q}'")
        results = safe_get(client.collect_search_results, q, "posts", 30)
        if results:
            new = 0
            for r in results:
                pid = r.get("id")
                ups = r.get("upvotes", 0)
                if pid and ups >= 2 and pid not in data["posts_by_id"]:
                    if collect_one(pid, data, max_comments=35):
                        new += 1
                    time.sleep(0.3)
            if new > 0:
                print(f"    → {new} new posts")
        time.sleep(0.4)
    save(data)

    # PHASE 4: Submolt exploration
    print("\n═══ PHASE 4: Submolt Deep Dives ═══")
    for submolt in EXPANSION_SUBMOLTS:
        print(f"  m/{submolt}...")
        for sort_type in ["top", "hot", "new"]:
            r = safe_get(client.get_submolt_feed, submolt, sort_type, 25)
            if r:
                posts = r.get("posts") or r.get("data", {}).get("posts", [])
                new = 0
                for p in posts:
                    pid = p.get("id")
                    if pid and pid not in data["posts_by_id"]:
                        ups = p.get("upvotes", 0)
                        if ups >= 2:
                            if collect_one(pid, data, max_comments=30):
                                new += 1
                            time.sleep(0.25)
                if new > 0:
                    print(f"    → {new} new from m/{submolt} ({sort_type})")
            time.sleep(0.3)
    save(data)

    # SUMMARY
    new_total = len(data["posts_by_id"])
    total_comments = sum(len(d.get("comments", [])) for d in data["posts_by_id"].values())
    print(f"\n{'='*60}")
    print(f"✓ Expansion collection complete")
    print(f"  Before: {initial_count} posts")
    print(f"  After:  {new_total} posts (+{new_total - initial_count} new)")
    print(f"  Total comments: {total_comments}")
    print(f"  Saved to {OUTFILE}")


if __name__ == "__main__":
    main()
