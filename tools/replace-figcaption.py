#!/usr/bin/env python3
"""
Замена инлайн-стилей <figcaption> на класс .caption ТОЛЬКО внутри <figure>,
которые содержат <img class="img-responsive"> с растровым src (.png/.jpg/.jpeg).

Схемы (flex), таблицы, <pre>, цитаты, svg — не трогаем.

По умолчанию dry-run. Применить: --apply
"""
import re, sys
from pathlib import Path

ROOT = Path(".")
DRY = "--apply" not in sys.argv

# Весь блок <figure>…</figure> (нежадно, DOTALL — многострочный)
figure_re = re.compile(r'<figure\b[^>]*>.*?</figure>', re.DOTALL)

# Признак "нужного" figure:
#   <img ... class="img-responsive" ... src="...(.png|.jpg|.jpeg)" ...>
img_re = re.compile(r'<img\b[^>]*>', re.DOTALL)
class_re = re.compile(r'class="[^"]*\bimg-responsive\b[^"]*"')
raster_re = re.compile(r'src="[^"]*\.(?:png|jpg|jpeg)(?:\?[^"]*)?"', re.IGNORECASE)

# Правила замены <figcaption>. Сначала более специфичные (с text-align),
# потом базовые — чтобы базовый не перехватил центрированные/левые.
CAPTION_RULES = [
    # с пробелами + text-align: center
    (re.compile(r'<figcaption style="margin-top: 0\.5rem; font-size: 0\.85rem; color: #4a4a40; text-align: center;"'),
     '<figcaption class="caption"'),
    # с пробелами + text-align: left
    (re.compile(r'<figcaption style="margin-top: 0\.5rem; font-size: 0\.85rem; color: #4a4a40; text-align: left;"'),
     '<figcaption class="caption"'),
    # без пробелов + text-align:left
    (re.compile(r'<figcaption style="margin-top:0\.5rem; font-size:0\.85rem; color:#4a4a40; text-align:left;"'),
     '<figcaption class="caption"'),
    # с пробелами, базовый
    (re.compile(r'<figcaption style="margin-top: 0\.5rem; font-size: 0\.85rem; color: #4a4a40;"'),
     '<figcaption class="caption"'),
    # без пробелов, базовый
    (re.compile(r'<figcaption style="margin-top:0\.5rem; font-size:0\.85rem; color:#4a4a40;"'),
     '<figcaption class="caption"'),
]

total_files = total_subs = total_figs = 0

for p in sorted(ROOT.glob("*.html")):
    s = p.read_text(encoding="utf-8")

    def process_figure(m: re.Match) -> str:
        global total_subs, total_figs
        block = m.group(0)

        # есть ли внутри <img> с class img-responsive И растровым src
        has_img = False
        for im in img_re.finditer(block):
            tag = im.group(0)
            if class_re.search(tag) and raster_re.search(tag):
                has_img = True
                break
        if not has_img:
            return block  # схема/таблица/svg/без картинки — не трогаем

        total_figs += 1
        new_block = block
        for pat, repl in CAPTION_RULES:
            new_block, n = pat.subn(repl, new_block)
            total_subs += n
        return new_block

    new = figure_re.sub(process_figure, s)
    if new != s:
        total_files += 1
        if not DRY:
            p.write_text(new, encoding="utf-8")
        print(f"[MATCH]  {p.name}")

print(f"\nИтого: файлов {total_files}, figure с растровой картинкой {total_figs}, замен {total_subs}")
print("(dry-run: файлы НЕ изменены)" if DRY else "(файлы изменены)")
