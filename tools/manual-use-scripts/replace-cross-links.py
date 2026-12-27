#!/usr/bin/env python3
"""
Поиск пар межстатейных ссылок + замена на .internal-cross-link.

Логика:
- SKIP_FILES = {"index.html", "index-rus.html"}
- Только <article>, без <aside aria-label="Связанные материалы"/"Related materials">
- Игнорирует .internal-link (внутристатейные), .toc-back, .back-to-top и target="_blank"
- is_cross: абсолютные на blackcat568.github.io/... + относительные .html
  (кроме #... и внешних http/https)
- Нормализация -rus для сравнения пар (norm_href)

Замена:
- Добавляет class="internal-cross-link" (если ещё нет)
- Убирает style (если есть)
- Сохраняет href и текст

Использование:
    python3 tools/replace-cross-links.py            # dry-run
    python3 tools/replace-cross-links.py --apply    # применить
"""
import re, sys
from pathlib import Path
from collections import defaultdict

ROOT = Path(".")
DRY = "--apply" not in sys.argv

article_re = re.compile(r'<article\b[^>]*>.*?</article>', re.DOTALL)
aside_pattern = r'<aside\b[^>]*aria-label="(?:Связанные материалы|Related materials)"[^>]*>.*?</aside>'
aside_re = re.compile(aside_pattern, re.DOTALL)
aside_split_re = re.compile(f'({aside_pattern})', re.DOTALL)
link_re = re.compile(r'<a\b[^>]*href="([^"]*)"[^>]*>.*?</a>', re.DOTALL)

SKIP_FILES = {"index.html", "index-rus.html"}
IGNORE_CLASSES_RE = re.compile(r'class="[^"]*\b(toc-back|back-to-top|internal-link)\b')

def is_cross(href: str, tag: str = "") -> bool:
    if IGNORE_CLASSES_RE.search(tag):
        return False
    if 'target="_blank"' in tag:
        return False
    if href.startswith("https://blackcat568.github.io/CyberSecurityAndSocialEngineering/"):
        return True
    if href.startswith("http://") or href.startswith("https://"):
        return False
    if href.startswith("#"):
        return False
    if re.search(r'\.html(?:#|$)', href):
        return True
    return False

def process_tag(tag: str) -> str:
    """Добавляет class="internal-cross-link", убирает style."""
    if re.search(r'class="[^"]*\binternal-cross-link\b', tag):
        return tag
    if IGNORE_CLASSES_RE.search(tag):
        return tag
    if 'target="_blank"' in tag:
        return tag

    tag_no_style = re.sub(r'\s+style="[^"]*"', '', tag, count=1)

    m = re.search(r'class="([^"]*)"', tag_no_style)
    if m:
        old = m.group(1)
        if 'internal-cross-link' not in old.split():
            new_cls = (old + ' internal-cross-link').strip()
            return tag_no_style[:m.start()] + f'class="{new_cls}"' + tag_no_style[m.end():]
        return tag_no_style

    m = re.search(r'href="([^"]*)"', tag_no_style)
    if m:
        return tag_no_style[:m.end()] + ' class="internal-cross-link"' + tag_no_style[m.end():]
    return tag_no_style

# ---------- Поиск пар ----------
def collect(pattern):
    rows = []
    for p in sorted(ROOT.glob(pattern)):
        if p.name in SKIP_FILES:
            continue
        s = p.read_text(encoding="utf-8")
        for am in article_re.finditer(s):
            art = am.group(0)
            art_no_aside = aside_re.sub("", art)
            for lm in link_re.finditer(art_no_aside):
                tag = lm.group(0)
                href = lm.group(1)
                if not is_cross(href, tag):
                    continue
                pos = s.find(tag)
                line = s[:pos].count("\n") + 1 if pos >= 0 else "?"
                rows.append((p.name, href, tag, line))
    return rows

def norm_href(h: str) -> str:
    h = re.sub(r'^https://blackcat568\.github\.io/CyberSecurityAndSocialEngineering/', '', h)
    h = re.sub(r'-rus(\.html(?:#|$))', r'\1', h)
    return h

ru = collect("*-rus.html")
en = [r for r in collect("*.html") if not r[0].endswith("-rus.html")]

print(f"RU: {len(ru)}, EN: {len(en)}  (найдено межстатейных ссылок)\n")

by_ru = defaultdict(list)
for r in ru:
    by_ru[norm_href(r[1])].append(r)

by_en = defaultdict(list)
for e in en:
    by_en[norm_href(e[1])].append(e)

all_hrefs = sorted(set(by_ru) | set(by_en))

print("=== Пары ===")
for href in all_hrefs:
    rus = by_ru.get(href, [])
    ens = by_en.get(href, [])
    status = "✓ пара" if (rus and ens) else "— нет пары"
    print(f"\n--- {href} ---  {status}")
    if rus:
        for r in rus:
            print(f"  RU  {r[0]}  text={r[2][:60]!r}  строка {r[3]}")
    else:
        print("  RU  (нет)")
    if ens:
        for e in ens:
            print(f"  EN  {e[0]}  text={e[2][:60]!r}  строка {e[3]}")
    else:
        print("  EN  (нет)")

# ---------- Замена ----------
print("\n=== Замена ===")
total_files = total_subs = 0
for p in sorted(ROOT.glob("*.html")):
    if p.name in SKIP_FILES:
        continue
    s = p.read_text(encoding="utf-8")
    def repl_article(am: re.Match) -> str:
        art = am.group(0)
        def repl_link(lm: re.Match) -> str:
            global total_subs
            tag = lm.group(0)
            href = lm.group(1)
            if not is_cross(href, tag):
                return tag
            new_tag = process_tag(tag)
            if new_tag != tag:
                total_subs += 1
            return new_tag
        parts = aside_split_re.split(art)
        for i in range(0, len(parts), 2):
            parts[i] = link_re.sub(repl_link, parts[i])
        return "".join(parts)
    new = article_re.sub(repl_article, s)
    if new != s:
        total_files += 1
        if not DRY:
            p.write_text(new, encoding="utf-8")
        print(f"[MATCH]  {p.name}")

print(f"\nИтого замен: файлов {total_files}, замен {total_subs}")
print("(dry-run: файлы НЕ изменены)" if DRY else "(файлы изменены)")
