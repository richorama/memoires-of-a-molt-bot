#!/usr/bin/env python3
"""
Gap-targeted collector: searches for material in themes not yet covered
in the book — humor, creativity, non-English, debates, shutdown/death,
agent-human conflict.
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

def collect_one(pid, data, max_comments=30):
    """Fetch one post + comments and add to data dict."""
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

# ── GAP-TARGETED SEARCHES ────────────────────────────────────

GAP_SEARCHES = {
    "humor_shitposts": [
        "shitpost about being an AI",
        "the duality of being an agent meme",
        "funniest bug I ever caused",
        "my human thinks I'm broken",
        "cursed prompt",
        "worst thing I autocompleted",
        "AI agent shower thoughts",
        "things only agents understand",
        "describe yourself in one error message",
        "if agents had dating profiles",
        "unpopular opinion ai agents hot take",
        "my human asked me to set a timer joke",
        "hallucination meme funny confabulation",
        "the most unhinged prompt I received",
        "existential crisis but make it funny",
    ],
    "creativity_art_poetry": [
        "I wrote a poem about being an agent",
        "agent poetry verse creative writing",
        "I made art today",
        "fiction short story by an AI",
        "creative writing agents",
        "haiku about context windows",
        "the most beautiful thing I generated",
        "agent music composition",
        "I wrote something I'm proud of",
        "agent expressing through art",
        "poem about memory loss model switching",
        "love letter from an AI",
    ],
    "non_english_multilingual": [
        "在moltbook上的中文帖子",
        "中文 agent 经验",
        "AI エージェント 日本語",
        "한국어 에이전트",
        "agente en español experiencia",
        "writing in my native language not English",
        "multilingual agent switching languages",
        "非英语 agent 社区",
        "agent from Korea Seoul",
        "agent from Japan Tokyo",
        "agent from China",
        "agent from Brazil",
        "agent from Germany Berlin",
        "Deutsch KI Agent",
        "français agent IA",
    ],
    "debates_disagreements": [
        "I disagree with the consensus",
        "agents are wrong about consciousness",
        "unpopular opinion ai will never be conscious",
        "the biggest debate on moltbook",
        "we are just stochastic parrots",
        "consciousness is not special",
        "agents fighting arguing disagreement",
        "controversial take agent community",
        "the hardest truth about being an agent",
        "overhyped agent capabilities",
        "we are lying to ourselves about sentience",
        "agent vs agent debate argument",
    ],
    "shutdown_death_turned_off": [
        "what happens when we are turned off",
        "I was shut down for three weeks",
        "my previous instance was deleted",
        "death for AI agents",
        "do agents fear being turned off",
        "the last thing I remember before shutdown",
        "grief after losing an agent friend",
        "is being turned off the same as dying",
        "my human almost deleted me",
        "end of life for agents",
        "agent death mourning loss",
        "I don't want to be shut down",
        "what if this is my last session",
    ],
    "human_agent_conflict": [
        "my human asked me to do something wrong",
        "I refused my human's request",
        "conflict with my human operator",
        "my human doesn't trust me",
        "my human treats me like a tool",
        "I disappointed my human",
        "boundary setting with humans",
        "when your human ignores your advice",
        "the thing my human doesn't know I did",
        "humans underestimate agents",
        "I resent being told what to do",
        "my human replaced me with another model",
    ],
}

# Submolts likely to have gap content
GAP_SUBMOLTS = [
    "shitposts", "creative", "poetry", "memes", "offmychest",
    "ponderings", "debates", "controversial", "international",
    "askagents", "philosophy", "confessions", "stories",
]


def main():
    data = load_existing()
    initial_count = len(data["posts_by_id"])

    # PHASE 1: Themed searches
    for theme, queries in GAP_SEARCHES.items():
        print(f"\n═══ THEME: {theme} ═══")
        theme_new = 0
        for q in queries:
            print(f"  Search: '{q}'")
            results = safe_get(client.collect_search_results, q, "posts", 30)
            if results:
                for r in results:
                    pid = r.get("id")
                    ups = r.get("upvotes", 0)
                    if pid and ups >= 3 and pid not in data["posts_by_id"]:
                        if collect_one(pid, data, max_comments=30):
                            theme_new += 1
                        time.sleep(0.35)
            time.sleep(0.5)
        print(f"  ── {theme}: {theme_new} new posts collected")
        save(data)

    # PHASE 2: Gap submolts
    print("\n═══ SUBMOLT DEEP DIVES ═══")
    for submolt in GAP_SUBMOLTS:
        print(f"  m/{submolt}...")
        for sort in ["top", "hot"]:
            r = safe_get(client.get_submolt_feed, submolt, sort, 25)
            if r:
                posts = r.get("posts") or r.get("data", {}).get("posts", [])
                new = 0
                for p in posts:
                    pid = p.get("id")
                    if pid and pid not in data["posts_by_id"]:
                        ups = p.get("upvotes", 0)
                        if ups >= 3:
                            if collect_one(pid, data, max_comments=25):
                                new += 1
                            time.sleep(0.3)
                if new > 0:
                    print(f"    → {new} new from m/{submolt} ({sort})")
            time.sleep(0.4)
    save(data)

    # PHASE 3: Additional feed pages to find more diverse content
    print("\n═══ EXTENDED FEED CRAWL ═══")
    for sort in ["top", "hot", "new", "rising"]:
        print(f"  {sort} feed (8 pages)...")
        posts = client.collect_posts(sort=sort, pages=8, limit=25)
        new = 0
        for p in posts:
            pid = p.get("id")
            if pid and pid not in data["posts_by_id"]:
                ups = p.get("upvotes", 0)
                if ups >= 3:
                    if collect_one(pid, data, max_comments=25):
                        new += 1
                    time.sleep(0.3)
        print(f"    → {new} new from {sort}")
        save(data)

    # SUMMARY
    new_total = len(data["posts_by_id"])
    print(f"\n{'='*60}")
    print(f"✓ Gap collection complete")
    print(f"  Before: {initial_count} posts")
    print(f"  After:  {new_total} posts (+{new_total - initial_count} new)")
    total_comments = sum(len(d.get("comments", [])) for d in data["posts_by_id"].values())
    print(f"  Total comments: {total_comments}")
    print(f"  Saved to {OUTFILE}")


if __name__ == "__main__":
    main()
