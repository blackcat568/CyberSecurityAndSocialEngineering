#!/usr/bin/env python3
import re, sys
from pathlib import Path

ROOT = Path(".")
DRY = "--apply" not in sys.argv

pat = re.compile(
    r'<details style="margin: 1\.5rem 0; padding: 0\.5rem; background: #f5f5f0; border-radius: 4px;">'
    r'(\s*)<summary style="cursor: pointer; font-weight: bold; padding: 0\.5rem;">'
)

def repl(m):
    return f'<details class="tldr-box">{m.group(1)}<summary class="tldr-summary">'

total_files = total_subs = 0
for p in sorted(ROOT.glob("*.html")):
    s = p.read_text(encoding="utf-8")
    new, n = pat.subn(repl, s)
    if n == 0:
        continue
    total_files += 1
    total_subs += n
    print(f"[REPLACED]  {p.name}: {n}")
    if not DRY:
        p.write_text(new, encoding="utf-8")

print(f"\nИтого: файлов {total_files}, замен {total_subs}")
print("(dry-run: файлы НЕ изменены)" if DRY else "(файлы изменены)")
