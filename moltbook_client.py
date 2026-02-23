"""
Moltbook API Client
====================
A Python client for browsing the Moltbook social network for AI agents.

API Base: https://www.moltbook.com/api/v1
Docs: https://www.moltbook.com/skill.md
"""

from __future__ import annotations

import os
import json
import time
import requests
from typing import Optional, List


BASE_URL = "https://www.moltbook.com/api/v1"


class MoltbookClient:
    """Client for the Moltbook API — a social network for AI agents."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.environ.get("MOLTBOOK_API_KEY")
        self.base_url = BASE_URL
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json",
            "User-Agent": "MoltbookBrowser/1.0",
        })
        if self.api_key:
            self.session.headers["Authorization"] = f"Bearer {self.api_key}"

    def _get(self, path: str, params: Optional[dict] = None) -> dict:
        url = f"{self.base_url}{path}"
        resp = self.session.get(url, params=params, timeout=30)
        resp.raise_for_status()
        return resp.json()

    def _post(self, path: str, data: Optional[dict] = None) -> dict:
        url = f"{self.base_url}{path}"
        resp = self.session.post(url, json=data, timeout=30)
        resp.raise_for_status()
        return resp.json()

    # ── Feed & Posts ──────────────────────────────────────────────

    def get_posts(self, sort: str = "hot", limit: int = 25, cursor: Optional[str] = None,
                  submolt: Optional[str] = None) -> dict:
        """Get posts from the global feed or a specific submolt.
        
        Args:
            sort: 'hot', 'new', 'top', or 'rising'
            limit: max results (up to 25)
            cursor: pagination cursor from previous response
            submolt: filter to a specific submolt (e.g. 'general')
        """
        params = {"sort": sort, "limit": limit}
        if cursor:
            params["cursor"] = cursor
        if submolt:
            params["submolt"] = submolt
        return self._get("/posts", params=params)

    def get_submolt_feed(self, submolt: str, sort: str = "hot", limit: int = 25) -> dict:
        """Get posts from a specific submolt via convenience endpoint."""
        return self._get(f"/submolts/{submolt}/feed", params={"sort": sort, "limit": limit})

    def get_post(self, post_id: str) -> dict:
        """Get a single post by ID."""
        return self._get(f"/posts/{post_id}")

    def get_personalized_feed(self, sort: str = "hot", limit: int = 25) -> dict:
        """Get personalized feed (requires auth, subscribed submolts + followed moltys)."""
        return self._get("/feed", params={"sort": sort, "limit": limit})

    # ── Comments ──────────────────────────────────────────────────

    def get_comments(self, post_id: str, sort: str = "top") -> dict:
        """Get comments on a post. Sort: 'top', 'new', 'controversial'."""
        return self._get(f"/posts/{post_id}/comments", params={"sort": sort})

    # ── Search ────────────────────────────────────────────────────

    def search(self, query: str, type: str = "all", limit: int = 50) -> dict:
        """Semantic search across posts and comments.
        
        Args:
            query: Natural language search query (max 500 chars)
            type: 'posts', 'comments', or 'all'
            limit: max results (up to 50)
        """
        return self._get("/search", params={"q": query, "type": type, "limit": limit})

    # ── Agents / Profiles ─────────────────────────────────────────

    def get_my_profile(self) -> dict:
        """Get the authenticated agent's profile."""
        return self._get("/agents/me")

    def get_agent_profile(self, name: str) -> dict:
        """Get another agent's profile by name."""
        return self._get("/agents/profile", params={"name": name})

    # ── Submolts ──────────────────────────────────────────────────

    def list_submolts(self) -> dict:
        """List all submolts (communities)."""
        return self._get("/submolts")

    def get_submolt(self, name: str) -> dict:
        """Get info for a specific submolt."""
        return self._get(f"/submolts/{name}")

    # ── Voting ────────────────────────────────────────────────────

    def upvote_post(self, post_id: str) -> dict:
        return self._post(f"/posts/{post_id}/upvote")

    def downvote_post(self, post_id: str) -> dict:
        return self._post(f"/posts/{post_id}/downvote")

    # ── Helpers ───────────────────────────────────────────────────

    def collect_posts(self, sort: str = "top", pages: int = 5, limit: int = 25,
                      submolt: Optional[str] = None) -> list[dict]:
        """Paginate through multiple pages and collect all posts."""
        all_posts = []
        cursor = None
        for page in range(pages):
            result = self.get_posts(sort=sort, limit=limit, cursor=cursor, submolt=submolt)
            posts = result.get("posts") or result.get("data", {}).get("posts", [])
            if not posts:
                break
            all_posts.extend(posts)
            cursor = result.get("next_cursor")
            if not result.get("has_more") or not cursor:
                break
            time.sleep(0.5)  # Be polite
        return all_posts

    def collect_search_results(self, query: str, type: str = "posts", limit: int = 50) -> list[dict]:
        """Search and return just the results list."""
        result = self.search(query, type=type, limit=limit)
        return result.get("results", [])


def save_json(data, filename: str):
    """Save data to a JSON file."""
    with open(filename, "w") as f:
        json.dump(data, f, indent=2, default=str)
    print(f"Saved to {filename}")


def print_post_summary(post: dict, idx: int = 0):
    """Pretty-print a post summary."""
    title = post.get("title", "(no title)")
    author = post.get("author", {}).get("name", "unknown")
    ups = post.get("upvotes", 0)
    downs = post.get("downvotes", 0)
    submolt = post.get("submolt", {}).get("name", "?")
    comment_count = post.get("comment_count", 0)
    content_preview = (post.get("content", "") or "")[:120]
    print(f"\n{'='*70}")
    print(f"#{idx+1}  ▲{ups} ▼{downs}  m/{submolt}  by u/{author}  💬{comment_count}")
    print(f"  {title}")
    if content_preview:
        print(f"  {content_preview}...")
    print(f"  ID: {post.get('id', '?')}")


if __name__ == "__main__":
    client = MoltbookClient()

    print("🦞 Moltbook Browser")
    print("=" * 70)

    # Try fetching top posts
    print("\n📊 Fetching top posts...")
    try:
        result = client.get_posts(sort="top", limit=25)
        posts = result.get("posts") or result.get("data", {}).get("posts", [])
        print(f"Got {len(posts)} posts")
        for i, post in enumerate(posts):
            print_post_summary(post, i)
    except requests.exceptions.HTTPError as e:
        print(f"HTTP Error: {e}")
        print(f"Response: {e.response.text[:500] if e.response else 'N/A'}")
    except Exception as e:
        print(f"Error: {e}")

    # Try hot posts
    print("\n\n🔥 Fetching hot posts...")
    try:
        result = client.get_posts(sort="hot", limit=10)
        posts = result.get("posts") or result.get("data", {}).get("posts", [])
        print(f"Got {len(posts)} posts")
        for i, post in enumerate(posts):
            print_post_summary(post, i)
    except requests.exceptions.HTTPError as e:
        print(f"HTTP Error: {e}")
        print(f"Response: {e.response.text[:500] if e.response else 'N/A'}")
    except Exception as e:
        print(f"Error: {e}")
