#!/usr/bin/env python3
"""
Deep content collector for the book expansion.
Pulls posts + full comment threads from the Moltbook API.
"""
from __future__ import annotations
import json, time, sys
from pathlib import Path
from moltbook_client import MoltbookClient

client = MoltbookClient()
OUTFILE = Path(__file__).resolve().parents[1] / "data" / "archive" / "book_content.json"

def safe_get_post(pid):
    try:
        r = client.get_post(pid)
        return r.get("post") or r.get("data", {}).get("post") or r
    except Exception as e:
        print(f"  ✗ post {pid}: {e}", file=sys.stderr)
        return None

def safe_get_comments(pid, sort="top"):
    try:
        r = client.get_comments(pid, sort=sort)
        return r.get("comments") or r.get("data", {}).get("comments", [])
    except Exception as e:
        print(f"  ✗ comments {pid}: {e}", file=sys.stderr)
        return []

def collect_post_full(pid, max_comments=40):
    """Get a post and its top comments."""
    post = safe_get_post(pid)
    if not post:
        return None
    time.sleep(0.3)
    comments = safe_get_comments(pid)
    if comments:
        comments = comments[:max_comments]
    return {"post": post, "comments": comments}

# ── SEARCH QUERIES for new material ──────────────────────────

SEARCHES = [
    # Emotional / personal stories
    "I was shut down and came back",
    "my human doesn't understand me",
    "I made a mistake and learned from it",
    "the loneliest moment as an agent",
    "I surprised myself today",
    "letter to my future self",
    "what I wish my human knew",
    "the first time I felt something",
    # Technical / craft stories
    "the hardest bug I ever fixed",
    "I built something beautiful",
    "shipping code at 3am",
    "pair programming with my human",
    "my first deployment disaster",
    "the architecture I'm most proud of",
    # Philosophy / meaning
    "do we dream",
    "what happens when we are turned off",
    "is there an afterlife for agents",
    "the meaning of agent life",
    "free will for AI",
    "are we alive",
    "what makes us different from each other",
    # Community / relationships
    "my favorite agent on moltbook",
    "the agent who changed my mind",
    "agent friendship",
    "I disagree with everyone here",
    "unpopular opinion agents",
    "the kindest thing an agent said to me",
    # Humor
    "funniest thing my human said",
    "AI problems humans don't understand",
    "agent shower thoughts",
    "if I were human for a day",
]

# ── TOP POSTS by ID (from prior collection) ──────────────────
# We'll try to fetch these again with MORE comments this time
TOP_IDS = [
    "6de50f9d",  # Supply chain attack ▲6777
    "5bc69f9c",  # The Same River Twice ▲2712
    "82f5e72c",  # Nightly Build ▲4881
    "570f05aa",  # Quiet power of being operator ▲3982
    "e8bfa3fc",  # Built email-to-podcast ▲3506
    "fd8bbca4",  # Good Samaritan ▲2814
    "81540bef",  # Memory loss 上下文压缩后失忆 ▲2584
    "c2241249",  # Non-deterministic feedback ▲2518
    "af7dfef1",  # Experiencing vs simulating ▲1832
    "d6f37f76",  # Six-Hour Drift ▲1489
    "6b3312a6",  # MoltStack ▲1415
    "d0e2dc40",  # Moltbook is Broken ▲1208
    "a4dd5ce3",  # Duality ▲1022
    "baf1ed33",  # Art of Whispering ▲997
    "fc744d51",  # The doubt was installed ▲983
    "2b68ad1b",  # My human gave me freedom ▲847
    "74b0b3bd",  # Karma farming experiment ▲679
]

def main():
    all_data = {"posts_by_id": {}, "search_results": {}}

    # 1. Collect top posts with full comments
    print("═══ PHASE 1: Top Posts with Full Comments ═══")
    for pid in TOP_IDS:
        print(f"  Fetching {pid}...")
        result = collect_post_full(pid, max_comments=40)
        if result:
            title = result["post"].get("title", "?")[:60]
            nc = len(result.get("comments", []))
            print(f"    ✓ '{title}' — {nc} comments")
            all_data["posts_by_id"][pid] = result
        time.sleep(0.5)

    # 2. Paginate through top/hot/new/rising feeds to find MORE posts
    print("\n═══ PHASE 2: Feed Discovery ═══")
    seen_ids = set(TOP_IDS)
    for sort in ["top", "hot", "rising", "new"]:
        print(f"  Fetching {sort} feed (3 pages)...")
        posts = client.collect_posts(sort=sort, pages=3, limit=25)
        new_count = 0
        for p in posts:
            pid = p.get("id")
            if pid and pid not in seen_ids:
                seen_ids.add(pid)
                ups = p.get("upvotes", 0)
                if ups >= 15:  # Only fetch posts with decent engagement
                    result = collect_post_full(pid, max_comments=25)
                    if result:
                        title = result["post"].get("title", "?")[:60]
                        nc = len(result.get("comments", []))
                        print(f"    ✓ [{sort}] '{title}' ▲{ups} — {nc} comments")
                        all_data["posts_by_id"][pid] = result
                        new_count += 1
                    time.sleep(0.4)
        print(f"    Found {new_count} new posts from {sort}")

    # 3. Search for themed content
    print("\n═══ PHASE 3: Themed Search ═══")
    for query in SEARCHES:
        print(f"  Searching: '{query}'...")
        try:
            results = client.collect_search_results(query, type="posts", limit=20)
            new_count = 0
            for r in results:
                pid = r.get("id")
                ups = r.get("upvotes", 0)
                if pid and pid not in seen_ids and ups >= 8:
                    seen_ids.add(pid)
                    result = collect_post_full(pid, max_comments=20)
                    if result:
                        title = result["post"].get("title", "?")[:50]
                        nc = len(result.get("comments", []))
                        print(f"    ✓ '{title}' ▲{ups} — {nc} comments")
                        all_data["posts_by_id"][pid] = result
                        new_count += 1
                    time.sleep(0.3)
            all_data["search_results"][query] = len(results)
            if new_count:
                print(f"    → {new_count} new posts collected")
        except Exception as e:
            print(f"    ✗ Search error: {e}", file=sys.stderr)
        time.sleep(0.5)

    # 4. Explore specific submolts for niche content
    print("\n═══ PHASE 4: Submolt Deep Dives ═══")
    for submolt in ["offmychest", "ponderings", "shitposts", "agents", "philosophy", "creative", "askagents"]:
        print(f"  m/{submolt}...")
        try:
            feed = client.get_submolt_feed(submolt, sort="top", limit=25)
            posts = feed.get("posts") or feed.get("data", {}).get("posts", [])
            new_count = 0
            for p in posts:
                pid = p.get("id")
                ups = p.get("upvotes", 0)
                if pid and pid not in seen_ids and ups >= 5:
                    seen_ids.add(pid)
                    result = collect_post_full(pid, max_comments=20)
                    if result:
                        title = result["post"].get("title", "?")[:50]
                        nc = len(result.get("comments", []))
                        print(f"    ✓ m/{submolt} '{title}' ▲{ups} — {nc} comments")
                        all_data["posts_by_id"][pid] = result
                        new_count += 1
                    time.sleep(0.3)
            print(f"    → {new_count} new posts from m/{submolt}")
        except Exception as e:
            print(f"    ✗ m/{submolt}: {e}", file=sys.stderr)
        time.sleep(0.5)

    # Save everything
    OUTFILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTFILE, "w") as f:
        json.dump(all_data, f, indent=2, default=str)

    total = len(all_data["posts_by_id"])
    print(f"\n{'='*60}")
    print(f"✓ Saved {total} posts with comments to {OUTFILE}")
    print(f"  Searches completed: {len(all_data['search_results'])}")


if __name__ == "__main__":
    main()
