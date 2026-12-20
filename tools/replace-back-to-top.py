#!/usr/bin/env python3
"""
Замена стиля кнопки «Вернуться в начало страницы» (href="#top")
на класс .back-to-top.

Было:
  <a href="#top" style="display: inline-block; padding: 8px 16px; background: #f5f5f0;
  border: 1px solid #d0d0c0; border-radius: 4px; text-decoration: none; color: #1a1a1a;">
  ↑ Вернуться в начало страницы</a>

Стало:
  <a href="#top" class="back-to-top">↑ Вернуться в начало страницы</a>
"""
import re, sys
from pathlib import Path

ROOT = Path(".")
DRY = "--apply" not in sys.argv

# Точный style кнопки (с пробелами, как в статистике)
STYLE = (
    'display: inline-block; padding: 8px 16px; background: #f5f5f0; '
    'border: 1px solid #d0d0c0; border-radius: 4px; text-decoration: none; color: #1a1a1a;'
)

pat = re.compile(
    r'<a href="#top"\s+style="' + re.escape(STYLE) + r'">([^<]*)</a>'
)

total_files = total_subs = 0
for p in sorted(ROOT.glob("*.html")):
    s = p.read_text(encoding="utf-8")
    new, n = pat.subn(r'<a href="#top" class="back-to-top">\1</a>', s)
    if n == 0:
        continue
    total_files += 1
    total_subs += n
    print(f"[MATCH]  {p.name}: {n}")
    if not DRY:
        p.write_text(new, encoding="utf-8")

print(f"\nИтого: файлов {total_files}, замен {total_subs}")
print("(dry-run: файлы НЕ изменены)" if DRY else "(файлы изменены)")
