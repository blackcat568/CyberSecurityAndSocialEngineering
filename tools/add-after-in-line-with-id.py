#!/usr/bin/env python3
"""
Добавляет id="lang-nav" к <nav aria-label="Language alternation"> и
class="nav-link" к первому <a> внутри него.

Запуск из корня репозитория:
    python3 tools/add-after-in-line-with-id.py --dry-run .
    python3 tools/add-after-in-line-with-id.py .

Идемпотентно: повторный запуск ничего не меняет.
"""

import re
import sys
from pathlib import Path

NAV_LANG_OPEN_RE = re.compile(
    r'<nav\b[^>]*\baria-label="Language alternation"[^>]*>',
    re.IGNORECASE | re.DOTALL,
)
NAV_ID_OPEN_RE = re.compile(
    r'<nav\b[^>]*\bid="lang-nav"[^>]*>',
    re.IGNORECASE | re.DOTALL,
)
NAV_CLOSE_RE = re.compile(r'</nav\s*>', re.IGNORECASE)
A_TAG_RE = re.compile(r'<a\b([^>]*?)(\s*/?>)', re.IGNORECASE | re.DOTALL)


def ensure_id_on_nav(text: str):
    changed = False

    def repl(m):
        nonlocal changed
        tag = m.group(0)
        if re.search(r'\bid\s*=\s*"lang-nav"', tag, re.IGNORECASE):
            return tag
        changed = True
        return re.sub(r'^<nav\b', '<nav id="lang-nav"', tag, count=1, flags=re.IGNORECASE)

    return NAV_LANG_OPEN_RE.sub(repl, text), changed


def add_class_inside_lang_nav(text: str):
    changed = False
    pos = 0
    out = []

    while True:
        m_open = NAV_ID_OPEN_RE.search(text, pos)
        if not m_open:
            out.append(text[pos:])
            break
        out.append(text[pos:m_open.start()])
        m_close = NAV_CLOSE_RE.search(text, m_open.end())
        if not m_close:
            out.append(text[m_open.start():])
            break
        inner = text[m_open.end():m_close.start()]
        m_a = A_TAG_RE.search(inner)
        if m_a:
            attrs = m_a.group(1)
            if not re.search(r'\bclass\s*=', attrs, re.IGNORECASE):
                new_a = f'<a{attrs} class="nav-link"{m_a.group(2)}'
                inner = inner[:m_a.start()] + new_a + inner[m_a.end():]
                changed = True
        out.append(m_open.group(0))
        out.append(inner)
        out.append(m_close.group(0))
        pos = m_close.end()

    return ''.join(out), changed


def process_file(path: Path, dry_run=False):
    text = path.read_text(encoding='utf-8')
    new_text, ch1 = ensure_id_on_nav(text)
    new_text, ch2 = add_class_inside_lang_nav(new_text)
    changed = ch1 or ch2
    if changed and not dry_run:
        path.write_text(new_text, encoding='utf-8')
    return changed, ch1, ch2


def main():
    dry_run = '--dry-run' in sys.argv
    args = [a for a in sys.argv[1:] if a != '--dry-run']
    if not args:
        args = ['.']

    files = []
    for arg in args:
        p = Path(arg)
        if p.is_dir():
            files.extend(p.glob('*.html'))
        elif p.suffix == '.html':
            files.append(p)

    for f in sorted(set(files)):
        changed, ch1, ch2 = process_file(f, dry_run=dry_run)
        tag = '[DRY]' if dry_run else '[OK]'
        if changed:
            print(f'{tag} {f.name}  (id={ch1}, class={ch2})')
        else:
            print(f'[--] {f.name}')


if __name__ == '__main__':
    main()
