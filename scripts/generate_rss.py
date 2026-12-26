import os
import re
import subprocess
from datetime import datetime, timezone
from xml.sax.saxutils import escape

BASE_URL = "https://blackcat568.github.io/CyberSecurityAndSocialEngineering"
SITE_TITLE = "CyberSecurity & Social Engineering"
SITE_DESC = "Research on cybersecurity, social engineering, and countering psychological manipulation."
OUTPUT_FILE = "feed.xml"

def get_git_date(filepath):
    try:
        res = subprocess.check_output(
            ["git", "log", "-1", "--format=%cI", filepath],
            stderr=subprocess.DEVNULL
        ).decode("utf-8").strip()
        if res:
            dt = datetime.fromisoformat(res)
            return dt.strftime("%a, %d %b %Y %H:%M:%S %z")
    except Exception:
        pass
    return datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")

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

items = []
for root, _, files in os.walk("."):
    if any(skip in root for skip in [".git", ".github", "scripts"]):
        continue
    for file in files:
        if file in ["index.html", "README.md", "LICENSE.md", "LICENSE.html"]:
            continue
        if file.endswith((".html", ".md")):
            path = os.path.join(root, file)
            rel_path = os.path.relpath(path, ".").replace("\\", "/")
            if file.endswith(".md"):
                rel_path = rel_path[:-3] + ".html"
            
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            
            title = extract_title(content, file.endswith(".html")) or file
            pub_date = get_git_date(path)
            url = f"{BASE_URL}/{rel_path}"
            
            items.append(f"""  <item>
    <title>{escape(title)}</title>
    <link>{escape(url)}</link>
    <guid>{escape(url)}</guid>
    <pubDate>{pub_date}</pubDate>
  </item>""")

rss = f"""<?xml version="1.0" encoding="UTF-8" ?>
<rss version="2.0" xmlns:atom="http://w3.org">
<channel>
  <title>{escape(SITE_TITLE)}</title>
  <link>{BASE_URL}/</link>
  <description>{escape(SITE_DESC)}</description>
  <language>en</language>
  <atom:link href="{BASE_URL}/feed.xml" rel="self" type="application/rss+xml" />
{chr(10).join(items)}
</channel>
</rss>"""

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    f.write(rss)
