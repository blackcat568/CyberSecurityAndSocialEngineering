#!/usr/bin/env python3
"""
Замена якорных ссылок в тексте (<a href="#...">) на класс .internal-link.

- Только ссылки вне <nav> (оглавление не трогаем).
- Не трогаем .toc-back, .back-to-top (уже унифицированы).
- Не трогаем внешние ссылки (target="_blank" или href="http...").
- Сохраняет href и текст.
- Если у <a> уже есть class (не toc-back/back-to-top) — добавляет internal-link.
- Идемпотентен: если class="internal-link" уже есть — пропускает.

Использование:
    python3 tools/replace-internal-links.py            # dry-run
    python3 tools/replace-internal-links.py --apply    # применить
"""
import re, sys
from pathlib import Path

ROOT = Path(".")
DRY = "--apply" not in sys.argv

nav_re = re.compile(r'<nav\b[^>]*>.*?</nav>', re.DOTALL)
link_re = re.compile(r'<a\b[^>]*href="#[^"]*"[^>]*>.*?</a>', re.DOTALL)

def process_tag(tag: str) -> str:
    """Добавляет class="internal-link" к тегу <a>, если его нет."""
    if re.search(r'class="[^"]*\binternal-link\b', tag):
        return tag
    if re.search(r'class="[^"]*\b(toc-back|back-to-top)\b', tag):
        return tag
    if 'target="_blank"' in tag or re.search(r'href="https?://', tag):
        return tag

    m = re.search(r'class="([^"]*)"', tag)
    if m:
        old = m.group(1)
        if 'internal-link' not in old.split():
            new_cls = (old + ' internal-link').strip()
            return tag[:m.start()] + f'class="{new_cls}"' + tag[m.end():]
        return tag

    m = re.search(r'href="([^"]*)"', tag)
    if m:
        return tag[:m.end()] + ' class="internal-link"' + tag[m.end():]
    return tag

total_files = total_subs = 0
for p in sorted(ROOT.glob("*.html")):
    s = p.read_text(encoding="utf-8")
    nav_spans = [(m.start(), m.end()) for m in nav_re.finditer(s)]

    def repl(m: re.Match) -> str:
        global total_subs
        if any(a <= m.start() < b for a, b in nav_spans):
            return m.group(0)
        tag = m.group(0)
        new_tag = process_tag(tag)
        if new_tag != tag:
            total_subs += 1
        return new_tag

    new = link_re.sub(repl, s)
    if new != s:
        total_files += 1
        if not DRY:
            p.write_text(new, encoding="utf-8")
        print(f"[MATCH]  {p.name}")

print(f"\nИтого: файлов {total_files}, замен {total_subs}")
print("(dry-run: файлы НЕ изменены)" if DRY else "(файлы изменены)")
