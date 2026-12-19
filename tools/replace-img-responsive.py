#!/usr/bin/env python3
"""
Dry-run / apply: замена инлайн-стилей адаптивных изображений на класс .img-responsive.

Три варианта стиля:
  1) max-width: 100%; height: auto; border-radius: 4px; border: 1px solid #d0d0c0;
  2) max-width: 100%; height: auto; border-radius: 4px; border: 1px solid #d0d0d0;
  3) max-width:100%; height:auto; border-radius:4px; border:1px solid #d0d0c0;

Скрипт НЕ предполагает заранее тег: он находит ЛЮБОЙ тег с таким style,
показывает его имя в отчёте и заменяет style на class="img-responsive".

- Только *.html в текущей папке.
- Все вхождения за один проход.
- Идемпотентен.

Использование:
    python3 tools/replace-img-responsive.py            # dry-run
    python3 tools/replace-img-responsive.py --apply    # применить
"""
import re, sys
from pathlib import Path
from collections import Counter

ROOT = Path(".")
DRY = "--apply" not in sys.argv

# Три варианта стиля. Захватываем:
#   group(1) — имя тега (img, div, figure, ...)
#   group(2) — всё до style="..." (атрибуты)
pats = [
    re.compile(r'<([a-zA-Z][a-zA-Z0-9]*)\b([^>]*?)\s+style="max-width: 100%; height: auto; border-radius: 4px; border: 1px solid #d0d0c0;"'),
    re.compile(r'<([a-zA-Z][a-zA-Z0-9]*)\b([^>]*?)\s+style="max-width: 100%; height: auto; border-radius: 4px; border: 1px solid #d0d0d0;"'),
    re.compile(r'<([a-zA-Z][a-zA-Z0-9]*)\b([^>]*?)\s+style="max-width:100%; height:auto; border-radius:4px; border:1px solid #d0d0c0;"'),
]

# Замена: <tag attrs class="img-responsive"
NEW = r'<\1\2 class="img-responsive"'

tag_counter = Counter()
total_files = total_subs = 0

for p in sorted(ROOT.glob("*.html")):
    s = p.read_text(encoding="utf-8")
    new = s
    file_counts = []
    for pat in pats:
        # сначала посчитаем теги для отчёта
        for m in pat.finditer(new):
            tag_counter[m.group(1).lower()] += 1
        new, n = pat.subn(NEW, new)
        file_counts.append(n)

    total_n = sum(file_counts)
    if total_n == 0:
        continue
    total_files += 1
    total_subs += total_n
    print(f"[MATCH]  {p.name}: {total_n}  (варианты: {file_counts})")
    if not DRY:
        p.write_text(new, encoding="utf-8")

print(f"\nИтого: файлов {total_files}, совпадений {total_subs}")
print("Теги, на которых стоит стиль:")
for tag, cnt in tag_counter.most_common():
    print(f"  <{tag}>: {cnt}")
print("(dry-run: файлы НЕ изменены)" if DRY else "(файлы изменены)")
