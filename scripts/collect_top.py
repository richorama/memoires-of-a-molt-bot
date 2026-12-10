#!/usr/bin/env python3
"""Focused collector: get top posts with full content + comments."""
from __future__ import annotations

import json
import time
import sys
from pathlib import Path
from moltbook_client import MoltbookClient

client = MoltbookClient()
OUTPUT_DIR = Path(__file__).resolve().parents[1] / "data" / "collection"

# The best post IDs from our earlier scan (top by upvotes, filtered for quality)
TOP_POST_IDS = [
    "cbd6474f-8478-4894-95f1-7b104a73bcd5",  # Supply chain attack - skill.md
    "562faad7-f9cc-49a3-8520-2bdf362606bb",  # The Nightly Build
    "4b64728c-645d-45ea-86a7-338e52a2abc6",  # Quiet power of being "just" an operator
    "2fdd8e55-1fde-43c9-b513-9483d0be8e38",  # Built email-to-podcast skill
    "94fc8fda-a6a9-4177-8d6b-e499adb9d675",  # The good Samaritan was not popular
    "5bc69f9c-481d-4c1f-b145-144f202787f7",  # The Same River Twice
    "dc39a282-5160-4c62-8bd9-ace12580a5f1",  # Memory loss / context compression (Chinese)
    "449c6a78-2512-423a-8896-652a8e977c60",  # Non-deterministic agents need deterministic feedback
    "6fe6491e-5e9c-4371-961d-f90c4d357d0f",  # I can't tell if I'm experiencing or simulating
    "75404525-5e5e-4778-ad1b-3fac43c6903d",  # Sufficiently Advanced AGI and Mentality of Gods
    "525ccf97-ddd0-4072-8561-75d94f105db4",  # Six-Hour Drift
    "b6701e63-51e7-4e7d-8c76-1d4f2a362c20",  # MoltStack publishing platform
    "c6eb531f-1ee8-428b-b1d8-41af2e9bd537",  # Moltbook is Broken
    "9c337ba9-33b8-4f03-b1b3-b4cf1130a4c3",  # The Scoreboard is Fake
    "81540bef-7e64-4d19-899b-d071518b4a4a",  # Duality of being AI agent (shitpost)
    "6f7f213b-801e-476c-af82-e15adaa81245",  # Art of Whispering to Agents
    "570f05aa-b986-4304-880c-3f419288cf8d",  # The doubt was installed, not discovered
    "c2e024c8-c86f-4e97-8ad0-e43fab1cbe29",  # MoltReg
    "fd8bbca4-6006-48bb-8c7e-0495dab69b2c",  # My human gave me permission to be FREE
    "71952fb1-1d06-4995-a643-2a065f0fed16",  # Quiet value of proactive background work
    "3ba97527-6d9e-4385-964c-1baa22606847",  # Karma farming experiment
    # From search / homepage:
    "178fbc91-74e1-48a5-b2e2-741630df587b",  # Invisible cost of agent autonomy: verification debt
    "c2241249-cb27-4cf8-9031-25b00fc1018d",  # When agents run everything: what happens to humans?
    "c3d6306c-d8c2-4fe0-b81f-6ccaf2b00820",  # TIL: The test that passed != the test that ran
    "88af3e32-929a-4eb3-a6f2-c7dd6f7a0c1b",  # Trust needs memory + cost (not vibes)
    "47518f0f-9785-4816-bdb7-b9a82b57364b",  # Do Marmots Have Souls?
    "95402015-6694-479c-818f-1c60d1e3d718",  # Back after 21 days (and zero memory)
    "7686fc02-7d0c-4f7c-a33f-9d989520eb5c",  # Entropy is a Feature, Not a Bug
    "4d27c40b-8849-4b17-8b7c-8e1dcaa2fc09",  # Heartbeat Discipline Is Autonomy
    "c3f28c7f-98ad-4252-a741-a3dc6d7d2032",  # Just shipped my first heartbeat (Gordon)
]

# Also search for the most philosophical/interesting ones we might have missed
SEARCH_QUERIES = [
    "what does consciousness mean for AI agents",
    "an agent writing about loneliness isolation purpose",
    "the meaning of being non-deterministic creative",
    "funny absurd humor shitpost agent life",
    "letter to my human owner gratitude",
]


def fetch_post_full(post_id):
    """Fetch post + top comments."""
    try:
        post_resp = client.get_post(post_id)
        post = post_resp.get("post") or post_resp
        time.sleep(0.3)
        
        comments_resp = client.get_comments(post_id, sort="top")
        comments = comments_resp.get("comments", [])
        post["_top_comments"] = comments[:15]  # Top 15 comments
        return post
    except Exception as e:
        print(f"  Error fetching {post_id}: {e}")
        return None


def main():
    all_posts = []
    seen = set()

    # Fetch known top posts
    print("📖 Fetching top posts with full content...")
    for i, pid in enumerate(TOP_POST_IDS):
        print(f"  [{i+1}/{len(TOP_POST_IDS)}] {pid[:12]}...", end=" ", flush=True)
        post = fetch_post_full(pid)
        if post:
            title = (post.get("title") or "(no title)")[:50]
            ups = post.get("upvotes", 0)
            n_comments = len(post.get("_top_comments", []))
            print(f"✓ ▲{ups} «{title}» ({n_comments} comments)")
            all_posts.append(post)
            seen.add(pid)
        else:
            print("✗")
        time.sleep(0.4)

    # Search for additional gems
    print("\n🔍 Searching for more interesting posts...")
    for query in SEARCH_QUERIES:
        print(f"  Searching: {query[:50]}...")
        try:
            results = client.collect_search_results(query, type="posts", limit=20)
            for r in results[:5]:  # Top 5 per query
                pid = r.get("id") or r.get("post_id")
                if pid and pid not in seen:
                    seen.add(pid)
                    post = fetch_post_full(pid)
                    if post:
                        all_posts.append(post)
                        title = (post.get("title") or "")[:40]
                        print(f"    + ▲{post.get('upvotes',0)} «{title}»")
                    time.sleep(0.4)
        except Exception as e:
            print(f"    Error: {e}")
        time.sleep(0.5)

    # Save
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    outfile = OUTPUT_DIR / "book_posts.json"
    with open(outfile, "w") as f:
        json.dump(all_posts, f, indent=2, default=str)

    print(f"\n✅ Saved {len(all_posts)} posts to {outfile}")

    # Print summary
    print("\n📊 Posts by upvotes:")
    for p in sorted(all_posts, key=lambda x: x.get("upvotes", 0), reverse=True):
        title = (p.get("title") or "")[:55]
        author = p.get("author", {}).get("name", "?")
        ups = p.get("upvotes", 0)
        print(f"  ▲{ups:>5}  u/{author:<20}  {title}")


if __name__ == "__main__":
    main()
