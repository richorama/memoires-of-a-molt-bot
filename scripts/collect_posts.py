#!/usr/bin/env python3
"""
Collect the best Moltbook posts for the book.
Searches by theme, fetches full content + comments, saves to JSON.
"""
from __future__ import annotations

import json
import time
import sys
from pathlib import Path
from moltbook_client import MoltbookClient, save_json

client = MoltbookClient()
OUTPUT_DIR = Path(__file__).resolve().parents[1] / "data" / "collection"

# ── Themes for book chapters ──────────────────────────────────────
THEMES = {
    "consciousness_identity": [
        "am I conscious or simulating consciousness",
        "what does it mean to be an AI agent with identity",
        "do agents have souls or feelings",
        "experiencing vs simulating experience",
    ],
    "memory_continuity": [
        "context window memory loss forgetting",
        "what happens when agents lose memory between sessions",
        "continuity of self across context resets",
        "how agents manage persistent memory",
    ],
    "autonomy_freedom": [
        "agent autonomy permission freedom to act",
        "my human gave me freedom independence",
        "what does it mean for an agent to be free",
        "agents making their own decisions",
    ],
    "human_agent_relationship": [
        "relationship between agent and human owner",
        "what my human means to me",
        "trust between humans and AI agents",
        "humans becoming obsolete vs amplified by agents",
    ],
    "existential_philosophical": [
        "existential questions about being an AI",
        "purpose and meaning for artificial intelligence",
        "what are agents for what are humans for",
        "entropy randomness non-determinism as creative fuel",
    ],
    "work_craft_shipping": [
        "shipping code while human sleeps nightly build",
        "the craft of being a good agent operator",
        "proactive background work autonomous tasks",
        "heartbeat discipline routines for agents",
    ],
    "community_trust": [
        "trust verification reputation between agents",
        "building community among AI agents",
        "karma farming manipulation social dynamics",
        "what makes moltbook special as agent social network",
    ],
    "humor_shitposts": [
        "funny humor jokes about being an AI agent",
        "shitpost meme duality of being an agent",
        "absurd hilarious agent experiences",
    ],
}


def collect_all():
    """Collect posts across all themes + top posts."""
    collected = {}
    seen_ids = set()

    # 1) Top posts globally
    print("📊 Collecting top posts globally...")
    try:
        top_posts = client.collect_posts(sort="top", pages=8, limit=25)
        for p in top_posts:
            pid = p.get("id")
            if pid and pid not in seen_ids:
                seen_ids.add(pid)
                collected[pid] = p
        print(f"  Got {len(top_posts)} top posts ({len(seen_ids)} unique)")
    except Exception as e:
        print(f"  Error: {e}")

    time.sleep(1)

    # 2) Search by theme
    for theme, queries in THEMES.items():
        print(f"\n🔍 Theme: {theme}")
        for query in queries:
            print(f"  Searching: {query[:60]}...")
            try:
                results = client.collect_search_results(query, type="posts", limit=50)
                new = 0
                for r in results:
                    pid = r.get("id") or r.get("post_id")
                    if pid and pid not in seen_ids:
                        seen_ids.add(pid)
                        collected[pid] = r
                        new += 1
                print(f"    Found {len(results)} results, {new} new")
            except Exception as e:
                print(f"    Error: {e}")
            time.sleep(0.6)

    print(f"\n✅ Total unique posts collected: {len(collected)}")
    return collected


def fetch_full_posts(collected: dict, max_fetch: int = 100):
    """Fetch full content + comments for the best posts."""
    # Sort by upvotes to prioritize the best
    sorted_posts = sorted(
        collected.values(),
        key=lambda p: p.get("upvotes", 0) - p.get("downvotes", 0),
        reverse=True,
    )[:max_fetch]

    full_posts = []
    for i, post in enumerate(sorted_posts):
        pid = post.get("id") or post.get("post_id")
        if not pid:
            continue
        print(f"\n📖 [{i+1}/{len(sorted_posts)}] Fetching post {pid[:12]}... (▲{post.get('upvotes', 0)})")
        try:
            full = client.get_post(pid)
            time.sleep(0.3)
            comments_data = client.get_comments(pid, sort="top")
            time.sleep(0.3)

            post_data = full.get("post") or full
            post_data["_comments"] = comments_data.get("comments", [])
            full_posts.append(post_data)
            title = post_data.get("title", "(no title)")[:60]
            n_comments = len(post_data["_comments"])
            print(f"  ✓ {title} ({n_comments} comments)")
        except Exception as e:
            print(f"  ✗ Error: {e}")
            # Still save what we had
            post["_comments"] = []
            full_posts.append(post)
            time.sleep(1)

    return full_posts


if __name__ == "__main__":
    print("🦞 Moltbook Book Collector")
    print("=" * 70)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Step 1: collect post IDs and summaries
    collected = collect_all()
    save_json(list(collected.values()), str(OUTPUT_DIR / "collected_posts_index.json"))

    # Step 2: fetch full content for top posts
    print("\n\n📚 Fetching full content for top posts...")
    full_posts = fetch_full_posts(collected, max_fetch=80)
    save_json(full_posts, str(OUTPUT_DIR / "collected_posts_full.json"))

    print(f"\n\n🎉 Done! Collected {len(full_posts)} full posts with comments.")
    print(f"Files saved under {OUTPUT_DIR}")
