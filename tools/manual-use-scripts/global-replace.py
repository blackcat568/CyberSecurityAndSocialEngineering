#!/usr/bin/env python3
"""
global-replace.py — массовая замена точного блока в HTML-файлах.

Замена:
  <p style="text-align: center; margin-top: 2rem;">
    <a href="#section0" style="text-decoration: none; font-weight: bold;">ТЕКСТ</a>
  </p>
на:
  <p class="center-mt2">
    <a href="#section0" class="toc-back">ТЕКСТ</a>
  </p>

- Только *.html в ТЕКУЩЕЙ папке (без рекурсии).
- Точное совпадение (пробелы/переносы как в шаблоне).
- Все вхождения в файле за один проход.
- Идемпотентен: повторный запуск ничего не меняет.

Использование (из корня рабочей копии):
    python3 tools/global-replace.py            # применить
    python3 tools/global-replace.py --dry-run  # только показать
"""

import re
import sys
from pathlib import Path

# ==================== CONFIG ====================
pat = re.compile(
    r'<p style="text-align: center; margin-top: 2rem;">\s*\n'
    r'\s*<a href="#section0" style="display: inline-block; padding: 8px 16px; '
    r'background: #f5f5f0; border: 1px solid #d0d0c0; border-radius: 4px; '
    r'text-decoration: none; color: #1a1a1a;">\s*\n'
    r'\s*([^<]*?)\s*\n'
    r'\s*</a>\s*\n'
    r'\s*</p>'
)

NEW_TEMPLATE = (
    '<p class="center-mt2">\n'
    '  <a href="#section0" class="toc-back">{text}</a>\n'
    '</p>'
)

ROOT = Path(".")          # текущая папка
DRY_RUN = "--dry-run" in sys.argv

SKIP_FILES = {
    "information-and-behavioral-hygiene-for-working-with-a-pc.html",
    "information-and-behavioral-hygiene-for-working-with-a-pc-rus.html",
}
# ================================================


def main() -> int:
    files = sorted(ROOT.glob("*.html"))   # только текущая папка, без рекурсии
    total_files = 0
    total_subs = 0

    for p in files:
        s = p.read_text(encoding="utf-8")

        def repl(m: re.Match) -> str:
            return NEW_TEMPLATE.format(text=m.group(1))

        new, n = pat.subn(repl, s)
        if n == 0:
            continue

        total_files += 1
        total_subs += n
        print(f"{p}: заменено {n}")

        if not DRY_RUN:
            p.write_text(new, encoding="utf-8")

    print(f"\nИтого: файлов изменено {total_files}, замен {total_subs}")
    if DRY_RUN:
        print("(режим --dry-run: файлы НЕ изменены)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
