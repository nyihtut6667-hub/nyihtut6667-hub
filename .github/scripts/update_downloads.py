#!/usr/bin/env python3
"""Sync exact all-versions download totals into README.md between markers."""
import json, re, urllib.request
from datetime import datetime, timezone

REPOS = [
    ("Deutsch Lernen bei mir", "nyihtut6667-hub/Lernen-bei-mir-"),
    ("Myitar Eain Android", "nyihtut6667-hub/myitar-eain-app"),
]

def releases(repo):
    out, page = [], 1
    while True:
        req = urllib.request.Request(
            f"https://api.github.com/repos/{repo}/releases?per_page=100&page={page}",
            headers={"Accept": "application/vnd.github+json", "User-Agent": "nyi-downloads-sync"})
        with urllib.request.urlopen(req, timeout=30) as r:
            batch = json.load(r)
        if not batch:
            return out
        out += batch
        page += 1

sections, grand = [], 0
for name, repo in REPOS:
    rows, total = [], 0
    for rel in releases(repo):
        count = sum(a.get("download_count", 0) for a in rel.get("assets", []))
        total += count
        rows.append(f"| {rel['tag_name']} | {count:,} |")
    grand += total
    sections.append(
        f"**{name}: {total:,} downloads (all versions)**\n\n"
        "| Version | Downloads |\n|---|---:|\n" + "\n".join(rows))

now = datetime.now(timezone.utc).strftime("%d %b %Y, %H:%M UTC")
block = ("<!-- DOWNLOADS:START -->\n"
         f"### 📥 Total Downloads — {grand:,}\n\n"
         + "\n\n".join(sections)
         + f"\n\n*Auto-synced hourly from GitHub Releases · Last sync: {now}*\n"
         "<!-- DOWNLOADS:END -->")

with open("README.md", encoding="utf-8") as f:
    readme = f.read()
new, n = re.subn(r"<!-- DOWNLOADS:START -->.*?<!-- DOWNLOADS:END -->",
                 block, readme, flags=re.S)
if n != 1:
    raise SystemExit(f"DOWNLOADS markers found: {n}, expected 1")
strip = lambda t: re.sub(r"Last sync: [^*]+", "", t)
if strip(new) != strip(readme):
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(new)
    print(f"Updated: grand total {grand:,}")
else:
    print(f"No change: grand total {grand:,}")
