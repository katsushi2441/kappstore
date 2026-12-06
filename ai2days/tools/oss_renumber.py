#!/usr/bin/python3
"""OSS 回の番号を詰め直す（画面が無くて飛ばした OSS があると番号が抜けるため・2026-12-06）。
  /usr/bin/python3 tools/oss_renumber.py <開始番号> <slug> <slug> …   … 並べた順に 開始番号, +1, … を振る
spec.json の php.no と、spec の文中の「第N弾」（ほかの回への言及も含めて同時に置き換え）を直し、
kapp_2days_episodes.php の該当の回の定義を消し（oss_episode.py で入れ直す）、exbridge.jp トップのカードの番号も直す。
公開前の回にだけ使う（公開済みの回の番号は変えない）。"""
import json, re, sys
from pathlib import Path
AI = Path(__file__).resolve().parent.parent
start = int(sys.argv[1]); slugs = sys.argv[2:]
specs = {s: json.load(open(AI / s / 'spec.json', encoding='utf-8')) for s in slugs}
old2new = {specs[s]['php']['no']: start + i for i, s in enumerate(slugs)}
print('付け替え:', {s: f"{specs[s]['php']['no']}→{start + i}" for i, s in enumerate(slugs)})
rx = re.compile(r'第(\d+)弾')
def fix(t):
    return rx.sub(lambda m: f'第{old2new.get(int(m.group(1)), int(m.group(1)))}弾', t)
for i, s in enumerate(slugs):
    t = fix(json.dumps(specs[s], ensure_ascii=False))
    d = json.loads(t); d['php']['no'] = start + i
    json.dump(d, open(AI / s / 'spec.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
EP = AI.parent / 'public' / 'kapp_2days_episodes.php'
e = EP.read_text(encoding='utf-8')
for s in slugs:
    m = re.search(rf"\n  '{re.escape(s)}' => \[\n.*?\n  \],\n", e, re.S)
    if m and 'oss_episode.py で生成' in m.group(0):
        e = e.replace(m.group(0), '\n', 1); print('回の定義を消した（入れ直す）:', s)
EP.write_text(re.sub(r'\n\n+(  \],?\n|\);)', r'\n\1', e), encoding='utf-8')
IX = Path('/home/kojima/work/exbridge_jp/index.html')
h = IX.read_text(encoding='utf-8')
for i, s in enumerate(slugs):
    h = re.sub(rf'(ai-2days-{re.escape(s)}#ref=top-2days"[^>]*><em>)第\d+弾', rf'\g<1>第{start + i}弾', h)
IX.write_text(h, encoding='utf-8')
print('完了')
