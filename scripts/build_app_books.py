#!/usr/bin/env python3
"""商品ページの「おすすめ書籍」を商品ごとに出すための対応表 public/kapp_books.php を作る（2026-12-19）。

本の紹介ページの中身 kmind/mind/inc/books/<slug>.json の related に書いてある kappstore の商品を見て、
1冊にしか結びついていない商品にだけ、その本を割り当てる（2冊以上に結びつく商品は既定の本のまま）。
公開されている本（Mind のページが 200 で、表紙が取れる）だけを使う。

  /usr/bin/python3 scripts/build_app_books.py        # 作る（配置は scripts/deploy.sh）
"""
import glob, html, json, os, re, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOKS = os.path.join(os.path.dirname(ROOT), "kmind", "mind", "inc", "books")
OUT = os.path.join(ROOT, "public", "kapp_books.php")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "KurageCaptureBot/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except Exception:
        return 0, ""


by_app = {}
info = {}
for f in sorted(glob.glob(os.path.join(BOOKS, "*.json"))):
    slug = os.path.basename(f)[:-5]
    d = json.load(open(f, encoding="utf-8"))
    ids = sorted(set(re.findall(r"app\.php\?id=([0-9a-f]{16})", json.dumps(d, ensure_ascii=False))))
    for i in ids:
        by_app.setdefault(i, []).append(slug)
    info[slug] = d

# 公開されている本だけを数える（非公開の本に結びつく商品が、公開の本を出せなくならないように）
public = {}
for slug in sorted({s for v in by_app.values() for s in v}):
    st, body = get(f"https://www.exdirect.net/mind/{slug}")
    m = re.search(r'<meta property="og:title" content="([^"]*)"', body)
    if st == 200 and m:
        public[slug] = m
    else:
        print(f"非公開・取れない本 {slug}: {st}")

table = {}
for app, slugs in sorted(by_app.items()):
    slugs = [s for s in slugs if s in public]
    if len(slugs) != 1:
        continue
    slug = slugs[0]
    m = public[slug]
    cst, _ = get(f"https://www.exdirect.net/mind/pub/{slug}/cover.jpg")
    if cst != 200:
        print(f"skip {app} {slug}: 表紙 {cst}")
        continue
    title = html.unescape(m.group(1)).split(" ― ")[0].split("｜")[0].strip()
    blurb = (info[slug].get("feature") or {}).get("title", "").strip()
    table[app] = [slug, title, blurb]
    print(f"{app} → {slug}「{title}」")

lines = ["<?php", "// scripts/build_app_books.py が作る。手で直さない。商品 id → [本の slug, 題名, ひとこと]", "return ["]
for app, (slug, title, blurb) in table.items():
    lines.append("  " + json.dumps(app) + " => [" + ", ".join(json.dumps(x, ensure_ascii=False) for x in (slug, title, blurb)) + "],")
lines.append("];")
open(OUT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(f"→ {OUT}（{len(table)}商品）")
