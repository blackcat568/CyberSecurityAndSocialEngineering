#!/usr/bin/env python3
"""
Оборачивает пару ссылок возврата .toc-back (через "|") в <p class="toc-nav">.

Было:
  <a href="#section0" class="toc-back"> ↑ To Table of Contents </a> |

  <a href="#section8" class="toc-back"> ↑ To Chapter Start </a>

Стало:
  <p class="toc-nav">
    <a href="#section0" class="toc-back"> ↑ To Table of Contents </a> |
    <a href="#section8" class="toc-back"> ↑ To Chapter Start </a>
  </p>

- Сохраняет href, текст ссылок (включая пробелы), отступы.
- Пустые строки вокруг не трогает.
- Только пары «ссылка + | + ссылка» (с переносом строки между ними).
- Идемпотентен.

Использование:
    python3 tools/wrap-toc-nav.py            # dry-run
    python3 tools/wrap-toc-nav.py --apply    # применить
"""
import re, sys
from pathlib import Path

ROOT = Path(".")
DRY = "--apply" not in sys.argv

pat = re.compile(
    r'(?P<indent>[ \t]*)<a href="(#[^"]+)" class="toc-back">([^<]*)</a>\s*\|\s*\n'
    r'\s*<a href="(#[^"]+)" class="toc-back">([^<]*)</a>'
)

def repl(m: re.Match) -> str:
    indent = m.group("indent")
    href1, text1 = m.group(2), m.group(3)
    href2, text2 = m.group(4), m.group(5)
    return (
        f'{indent}<p class="toc-nav">\n'
        f'{indent}  <a href="{href1}" class="toc-back">{text1}</a> |\n'
        f'{indent}  <a href="{href2}" class="toc-back">{text2}</a>\n'
        f'{indent}</p>'
    )

total_files = total_subs = 0
for p in sorted(ROOT.glob("*.html")):
    s = p.read_text(encoding="utf-8")
    new, n = pat.subn(repl, s)
    if n == 0:
        continue
    total_files += 1
    total_subs += n
    print(f"[MATCH]  {p.name}: {n}")
    if not DRY:
        p.write_text(new, encoding="utf-8")

print(f"\nИтого: файлов {total_files}, замен {total_subs}")
print("(dry-run: файлы НЕ изменены)" if DRY else "(файлы изменены)")
