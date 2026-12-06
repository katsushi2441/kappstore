#!/usr/bin/env python3
"""回を足したときの誘導枠3か所と exbridge.jp トップのカードに、その回を足す（第12弾から・2026-12-05）。
  /usr/bin/python3 tools/add_links.py <slug> <no> <チップの名前> <製品名> <選ぶ語の正規表現> <カードの見出し> <カードの説明>
  - kpayload/scripts/ai2days.ts（/oss/・/saas/・/ai-system/・vibeblog）… AI2DAYS_EPISODES と TEXT_TO_EPISODE（先頭に足す）
  - ainews/theme/php/ai2days.php（/ai-it-news/）… ai2d_episodes と ai2d_pick
  - browser_agent/note_2days_block.py（note）… EPISODES と PICK
  - exbridge_jp/index.html … 第◯弾のカードを最後に
すでに入っていれば何もしない。正規表現は 3 か所で同じもの（英字は (?<![A-Za-z])…(?![A-Za-z]) で囲む）。"""
import re, sys
slug, no, label, product, rx, ctitle, ctext = sys.argv[1:8]
W = "/home/kojima/work/"

def edit(p, fn):
    s = open(p, encoding="utf-8").read(); t = fn(s)
    if t != s: open(p, "w", encoding="utf-8").write(t); print("  直した", p)
    else: print("  そのまま", p)

def ts(s):
    if f"slug: '{slug}'" in s: return s
    s = re.sub(r"(\n\]\n\n/\*\* 分野)", f"\n  {{ slug: '{slug}', label: '{label}', product: '{product}' }},\\1", s, count=1)
    return s.replace("const TEXT_TO_EPISODE: Array<[RegExp, string]> = [\n", f"const TEXT_TO_EPISODE: Array<[RegExp, string]> = [\n  [/{rx}/iu, '{slug}'],\n", 1)
def php(s):
    if f"'{slug}' =>" in s: return s
    s = re.sub(r"(\n        \];\n    \}\n\n    function ai2d_pick)", f"\n            '{slug}' => '{label}',\\1", s, count=1)
    return s.replace("        static $map = [\n", f"        static $map = [\n            ['/{rx}/iu', '{slug}'],\n", 1)
def note(s):
    if f"('{slug}'," in s: return s
    s = re.sub(r"\)\]\nPICK = \[\n", f"), ('{slug}', '{label}')]\nPICK = [\n    (r'{rx}', '{slug}'),\n", s, count=1)
    return s
def card(s):
    if f"ai-2days-{slug}#ref=top-2days" in s: return s
    last = list(re.finditer(r'<a class="t2-c" href="https://kappstore\.exbridge\.jp/ai-2days-[a-z0-9-]+#ref=top-2days"[^>]*>.*?</a>', s))[-1]
    c = f'<a class="t2-c" href="https://kappstore.exbridge.jp/ai-2days-{slug}#ref=top-2days" target="_blank" rel="noopener"><em>第{no}弾</em><b>{ctitle}</b><span>{ctext}</span></a>'
    return s[:last.end()] + c + s[last.end():]
edit(W + "kpayload/scripts/ai2days.ts", ts)
edit(W + "ainews/theme/php/ai2days.php", php)
edit(W + "browser_agent/note_2days_block.py", note)
edit(W + "exbridge_jp/index.html", card)
