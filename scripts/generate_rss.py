import os
import re
import subprocess
from datetime import datetime, timezone
from xml.sax.saxutils import escape

BASE_URL = "https://blackcat568.github.io/CyberSecurityAndSocialEngineering"
SITE_TITLE = "CyberSecurity & Social Engineering"
SITE_DESC = "Research on cybersecurity, social engineering, and countering psychological manipulation."
OUTPUT_FILE = "feed.xml"

EXCLUDED_FILES = {
    "index.html",
    "index-rus.html",
    "license.html",
    "license-rus.html",
    "google5ad850875225292c.html",
    "README.md",
    "LICENSE.md",
}

def get_git_datetime(filepath):
    try:
        res = subprocess.check_output(
            ["git", "log", "-1", "--format=%cI", filepath],
            stderr=subprocess.DEVNULL
        ).decode("utf-8").strip()
        if res:
            return datetime.fromisoformat(res)
    except Exception:
        pass
    return datetime.now(timezone.utc)

def extract_title(content, is_html):
    if is_html:
        match = re.search(r"<h1[^>]*>(.*?)</h1>", content, re.IGNORECASE | re.DOTALL)
        if match:
            return re.sub(r"<[^>]+>", "", match.group(1)).strip()
    else:
        match = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
        if match:
            return match.group(1).strip()
    return None

entries = {}
for root, _, files in os.walk("."):
    if any(skip in root for skip in [".git", ".github", "scripts", "assets", "books", "logotypes", "pictures", "tools", "pagefind", "_site"]):
        continue
    for file in files:
        if file in EXCLUDED_FILES or file.startswith("google"):
            continue
        if file.endswith(".html"):
            path = os.path.join(root, file)
            rel_path = os.path.relpath(path, ".").replace("\\", "/")
            if rel_path in entries:
                continue

            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()

            title = extract_title(content, True) or file
            dt = get_git_datetime(path)
            url = f"{BASE_URL}/{rel_path}"

            entries[rel_path] = (dt, f"""  <item>
    <title>{escape(title)}</title>
    <link>{escape(url)}</link>
    <guid>{escape(url)}</guid>
    <pubDate>{dt.strftime("%a, %d %b %Y %H:%M:%S %z")}</pubDate>
  </item>""")

sorted_items = [item for _, item in sorted(entries.values(), key=lambda x: x[0], reverse=True)]

rss = f"""<?xml version="1.0" encoding="UTF-8" ?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>{escape(SITE_TITLE)}</title>
  <link>{BASE_URL}/</link>
  <description>{escape(SITE_DESC)}</description>
  <language>en</language>
  <atom:link href="{BASE_URL}/feed.xml" rel="self" type="application/rss+xml" />
{chr(10).join(sorted_items)}
</channel>
</rss>"""

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    f.write(rss)
