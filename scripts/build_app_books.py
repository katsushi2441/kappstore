#!/usr/bin/env python3
"""商品ページの「おすすめ書籍」を商品ごとに出すための対応表 public/kapp_books.php を作る（2026-12-19）。

本の紹介ページの中身 kmind/mind/inc/books/<slug>.json の related に書いてある kappstore の商品を見て、
その本を割り当てる。2冊以上に結びつく商品には、先に出した本を出す（2026-12-22 利用者「おすすめ書籍は先に出した本を出す決まりに変えて」）。
先に出したかどうかは、kmind で books/<slug>.json を最初にコミットした時刻で決める。
公開されている本（Mind のページが 200 で、表紙が取れる）だけを使う。

  /usr/bin/python3 scripts/build_app_books.py        # 作る（配置は scripts/deploy.sh）
"""
import glob, html, json, os, re, subprocess, urllib.request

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


# 上の決まりで出る1冊に加えて、並べて案内する本（2026-12-29 利用者「両方案内すれば」）。商品 id → [本の slug, …]
ALSO = {"224e141f77bd07a8": ["ai-chatbot"]}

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

def first_added(slug):
    """kmind で books/<slug>.json を最初にコミットした時刻（UNIX 秒）。まだコミットされていなければ今より後として扱う。"""
    out = subprocess.run(
        ["git", "-C", os.path.dirname(BOOKS), "log", "--diff-filter=A", "--format=%at", "--", f"books/{slug}.json"],
        capture_output=True, text=True).stdout.split()
    return int(out[-1]) if out else 1 << 62


def entry(slug, app):
    """[slug, 題名, ひとこと]。表紙が取れない本は None"""
    cst, _ = get(f"https://www.exdirect.net/mind/pub/{slug}/cover.jpg")
    if cst != 200:
        print(f"skip {app} {slug}: 表紙 {cst}")
        return None
    title = html.unescape(public[slug].group(1)).split(" ― ")[0].split("｜")[0].strip()
    return [slug, title, (info[slug].get("feature") or {}).get("title", "").strip()]


table = {}
for app, slugs in sorted(by_app.items()):
    slugs = sorted((s for s in slugs if s in public), key=lambda s: (first_added(s), s))
    if not slugs:
        continue
    e = entry(slugs[0], app)
    if not e:
        continue
    also = [x for x in (entry(s, app) for s in ALSO.get(app, []) if s in public and s != slugs[0]) if x]
    table[app] = e + ([also] if also else [])
    print(f"{app} → " + "・".join(f"{x[0]}「{x[1]}」" for x in [e] + also))

lines = ["<?php", "// scripts/build_app_books.py が作る。手で直さない。商品 id → [本の slug, 題名, ひとこと, （あれば）並べて出す本の配列]", "return ["]
for app, e in table.items():
    lines.append("  " + json.dumps(app) + " => [" + ", ".join(json.dumps(x, ensure_ascii=False) for x in e) + "],")
lines.append("];")
open(OUT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(f"→ {OUT}（{len(table)}商品）")
