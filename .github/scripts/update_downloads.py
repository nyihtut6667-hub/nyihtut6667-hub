#!/usr/bin/env python3
"""Sync exact all-versions download totals into README.md between markers.

Deutsch Lernen bei mir is the public project. Myitar Eain is still a
Beta Preview (not a public launch yet), so its downloads are reported
separately and are not counted in the public total. A combined
all-versions figure is shown for exactness.
"""
import json, re, urllib.request
from datetime import datetime, timezone

# (display name, repo, is_public)
REPOS = [
    ("Deutsch Lernen bei mir", "nyihtut6667-hub/Lernen-bei-mir-", True),
    ("Myitar Eain Android — Beta Preview", "nyihtut6667-hub/myitar-eain-app", False),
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

sections, public_total, beta_total = [], 0, 0
for name, repo, is_public in REPOS:
    rows, total = [], 0
    for rel in releases(repo):
        count = sum(a.get("download_count", 0) for a in rel.get("assets", []))
        total += count
        rows.append(f"| {rel['tag_name']} | {count:,} |")
    if is_public:
        public_total += total
        heading = f"**{name}: {total:,} downloads (all versions)**"
    else:
        beta_total += total
        heading = (f"**{name}: {total:,} downloads (all versions)**\n\n"
                   "> 🚧 Beta Preview only — not a public launch yet "
                   "(စမ်းသပ်ဆဲ Beta Preview သာဖြစ်ပြီး Public launch မလုပ်ရသေးပါ). "
                   "These beta downloads are not counted in the public total above.")
    sections.append(
        heading + "\n\n"
        "| Version | Downloads |\n|---|---:|\n" + "\n".join(rows))

grand = public_total + beta_total
now = datetime.now(timezone.utc).strftime("%d %b %Y, %H:%M UTC")
block = ("<!-- DOWNLOADS:START -->\n"
         f"### 📥 Total Downloads — {public_total:,} (public)\n\n"
         + "\n\n".join(sections)
         + f"\n\n*Combined all versions (public + Beta Preview): {grand:,} · "
           f"Auto-synced hourly from GitHub Releases · Last sync: {now}*\n"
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
    print(f"Updated: public total {public_total:,}, beta preview {beta_total:,}, combined {grand:,}")
else:
    print(f"No change: public total {public_total:,}, beta preview {beta_total:,}, combined {grand:,}")
