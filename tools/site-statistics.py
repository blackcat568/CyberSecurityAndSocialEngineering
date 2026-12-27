#!/usr/bin/env python3
"""
Собирает статистику по HTML-статьям сайта и пишет JSON в statistics/.

- Английские: *.html (кроме *-rus.html и исключённых)
- Русские: *-rus.html
- Исключены: index, license, google..., website-statistics*

Метрики:
- words_text: слова текста (вне <code>/<pre>/<script>/<style>)
- words_code: слова кода (внутри <code>/<pre>/<script>/<style>)
- html_schemes: HTML-схемы (пока по max-width:860px;...)
- svg_schemes: <svg>
- tables: <table>
- images: растровые <img> (png/jpg/jpeg/webp/gif)

Использование:
    python3 tools/site-statistics.py
"""
import re, json
from pathlib import Path

ROOT = Path(".")
OUT_DIR = ROOT / "statistics"
OUT_DIR.mkdir(exist_ok=True)

EXCLUDED = {
    "index.html", "index-rus.html",
    "license.html", "license-rus.html",
    "google5ad850875225292c.html",
    "website-statistics.html", "website-statistics-rus.html",
}

article_re = re.compile(r'<article\b[^>]*>(.*?)</article>', re.DOTALL)
tag_re = re.compile(r'<[^>]+>')
code_re = re.compile(r'<(code|pre|script|style)\b[^>]*>(.*?)</\1>', re.DOTALL | re.IGNORECASE)
svg_re = re.compile(r'<svg\b', re.IGNORECASE)
table_re = re.compile(r'<table\b', re.IGNORECASE)
img_re = re.compile(r'<img\b[^>]*>', re.IGNORECASE)
raster_re = re.compile(r'src="[^"]*\.(?:png|jpg|jpeg|webp|gif)(?:\?[^"]*)?"', re.IGNORECASE)
html_scheme_re = re.compile(r'max-width:860px;margin:0 auto;display:flex;align-items:center;gap:12px;')

def stats_for(path: Path):
    s = path.read_text(encoding="utf-8", errors="ignore")
    art = article_re.search(s)
    body = art.group(1) if art else ""

    code_text = " ".join(m.group(2) for m in code_re.finditer(body))
    code_words = len(tag_re.sub(" ", code_text).split())

    body_no_code = code_re.sub(" ", body)
    text_words = len(tag_re.sub(" ", body_no_code).split())

    return {
        "words_text": text_words,
        "words_code": code_words,
        "html_schemes": len(html_scheme_re.findall(body)),
        "svg_schemes": len(svg_re.findall(body)),
        "tables": len(table_re.findall(body)),
        "images": sum(1 for m in img_re.finditer(body) if raster_re.search(m.group(0))),
    }

def collect(pattern, out_file, exclude_rus=False):
    rows = []
    for p in sorted(ROOT.glob(pattern)):
        if p.name in EXCLUDED:
            continue
        if exclude_rus and p.name.endswith("-rus.html"):
            continue
        rows.append({"file": p.name, **stats_for(p)})
    rows.sort(key=lambda r: r["file"])
    (OUT_DIR / out_file).write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"statistics/{out_file}: {len(rows)} статей")

collect("*.html", "statistics-data.json", exclude_rus=True)
collect("*-rus.html", "statistics-data-rus.json")
