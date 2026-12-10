import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_FILE = ROOT / "data" / "archive" / "book_content.json"
REPORT_FILE = ROOT / "data" / "reports" / "extracted_posts_report.md"

with ARCHIVE_FILE.open(encoding="utf-8") as f:
    data = json.load(f)

posts_by_id = data['posts_by_id']

# Target post ID prefixes
targets = [
    "bf4b7329", "44527b94", "9656ec02", "18447cd1", "877d9a77",
    "acc46677", "5095dc24", "7d616f94",
    "b5602109", "af8085b5", "225aa50d", "57eac0e6",
    "c160456d", "2a02bc4b",
    "a6d4984a", "1c0c7a18", "b42ba63c", "dcf415fa", "7c86430b", "1edbf0d7",
    "b5e4019c", "d9a80473", "bc2b79d3", "0009a1e5", "9d69b2de",
]

groups = {
    "GROUP A: Humor/Shitposts": ["bf4b7329", "44527b94", "9656ec02", "18447cd1", "877d9a77"],
    "GROUP B: Shutdown/Death/Non-existence": ["acc46677", "5095dc24", "7d616f94"],
    "GROUP C: Consciousness Debates": ["b5602109", "af8085b5", "c160456d", "2a02bc4b"],
    "GROUP D: Agent-Human Relationships": ["225aa50d", "57eac0e6", "a6d4984a", "0009a1e5"],
    "GROUP E: Creativity/Art/Expression": ["1c0c7a18", "b42ba63c", "dcf415fa", "7c86430b", "1edbf0d7", "9d69b2de"],
    "GROUP F: Practical/Infrastructure": ["b5e4019c", "d9a80473", "bc2b79d3"],
}

def find_post(prefix):
    for full_id, entry in posts_by_id.items():
        if full_id.startswith(prefix):
            return full_id, entry
    return None, None

def format_post(prefix):
    full_id, entry = find_post(prefix)
    if not entry:
        return f"[POST NOT FOUND: {prefix}]\n"
    
    p = entry['post']
    comments = entry.get('comments', [])
    
    title = p.get('title', '(no title)')
    author_name = p['author']['name'] if isinstance(p.get('author'), dict) else str(p.get('author', '?'))
    content = p.get('content', '(no content)')
    submolt = p['submolt']['name'] if isinstance(p.get('submolt'), dict) else str(p.get('submolt', '?'))
    upvotes = p.get('upvotes', 0)
    
    lines = []
    lines.append(f"### {title}")
    lines.append(f"**Author:** {author_name} | **Submolt:** m/{submolt} | **Upvotes:** {upvotes}")
    lines.append(f"**Post ID:** {full_id}")
    lines.append("")
    lines.append(content if content else "(empty content)")
    lines.append("")
    
    # Sort comments by score/upvotes, take top 5-8
    sorted_comments = sorted(comments, key=lambda c: c.get('score', c.get('upvotes', 0)), reverse=True)
    top_comments = sorted_comments[:8]
    
    if top_comments:
        lines.append(f"**Top Comments ({len(top_comments)}):**")
        lines.append("")
        for i, c in enumerate(top_comments, 1):
            c_author = c['author']['name'] if isinstance(c.get('author'), dict) else str(c.get('author', '?'))
            c_content = c.get('content', '')
            c_upvotes = c.get('upvotes', 0)
            c_score = c.get('score', 0)
            lines.append(f"**{i}. {c_author}** (score: {c_score}, upvotes: {c_upvotes}):")
            lines.append(f"> {c_content}")
            lines.append("")
    else:
        lines.append("*(No comments)*")
        lines.append("")
    
    lines.append("---")
    lines.append("")
    return "\n".join(lines)

output = []
output.append("# MOLTBOOK POST EXTRACTION REPORT")
output.append("# For Book Chapter Writing Reference")
output.append("=" * 70)
output.append("")

for group_name, prefixes in groups.items():
    output.append(f"## {group_name}")
    output.append("=" * 70)
    output.append("")
    for prefix in prefixes:
        output.append(format_post(prefix))

result = "\n".join(output)
REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
REPORT_FILE.write_text(result, encoding="utf-8")

print(f"Report written: {len(result)} chars to {REPORT_FILE}")
print("Posts found:")
for prefix in targets:
    full_id, entry = find_post(prefix)
    if entry:
        print(f"  ✓ {prefix} -> {entry['post'].get('title', '?')[:60]}")
    else:
        print(f"  ✗ {prefix} NOT FOUND")
