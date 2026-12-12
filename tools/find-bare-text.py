#!/usr/bin/env python3
"""Находит 'голый' текст вне блочных тегов в HTML-файлах."""

import os
import re
from html.parser import HTMLParser

# Теги, внутри которых текст допустим (блочные/абзацные)
ALLOWED_PARENTS = {
    'p', 'li', 'td', 'th', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
    'figcaption', 'blockquote', 'pre', 'code', 'summary', 'dt', 'dd',
    'caption', 'label', 'button', 'a', 'span', 'strong', 'em', 'b', 'i',
    'u', 'small', 'sub', 'sup', 'time', 'abbr', 'cite', 'q', 'mark',
    'del', 'ins', 's', 'textarea', 'option', 'legend', 'title'
}

class TextFinder(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.problems = []

    def handle_starttag(self, tag, attrs):
        self.stack.append(tag)

    def handle_endtag(self, tag):
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()

    def handle_data(self, data):
        text = data.strip()
        if not text:
            return
        # Пропускаем скрипты и стили
        if any(t in ('script', 'style') for t in self.stack):
            return
        # Если текст не внутри разрешённого тега — это проблема
        if not any(t in ALLOWED_PARENTS for t in self.stack):
            self.problems.append((self.getpos(), text[:60]))

def check_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    parser = TextFinder()
    parser.feed(content)
    return parser.problems

ROOT = "."
SKIP_DIRS = {".git", "node_modules", "assets", "pictures", ".github"}

for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
    for name in filenames:
        if not name.lower().endswith((".html", ".htm")):
            continue
        path = os.path.join(dirpath, name)
        problems = check_file(path)
        if problems:
            print(f"\n=== {path} ===")
            for (line, col), text in problems:
                print(f"  строка {line}, колонка {col}: {text!r}")
